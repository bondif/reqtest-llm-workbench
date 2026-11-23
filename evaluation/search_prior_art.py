#!/usr/bin/env python3
"""Reproducible, inference-free literature search for ReqTest prior art.

Queries OpenAlex, Crossref, and arXiv APIs; saves raw search metadata and a
DOI/title-deduplicated candidate set. Human title/abstract screening remains
necessary and is documented separately from this discovery script.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

QUERIES = {
    "requirements_tests": 'large language model natural language software requirements test case generation',
    "rest_api": 'LLM REST API test generation requirements OpenAPI',
    "traceability_mutation": 'LLM requirements traceability mutation testing generated software tests',
}
ARXIV_QUERIES = {
    "requirements_tests": 'all:"software requirements" AND all:"test generation" AND all:"large language model"',
    "rest_api": 'all:"REST API" AND all:"test generation" AND all:requirements',
    "traceability_mutation": 'all:"requirements traceability" AND all:"large language model" AND all:"software testing"',
}
OUT = Path(__file__).resolve().parents[1] / "results" / "literature" / "systematic-refresh-2026-10-12"
UA = "ReqTestLiteratureAudit/1.0 (research reproducibility; contact: repository maintainer)"
DATE_START = "2022-01-01"
DATE_END = "2026-10-12"


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, application/atom+xml"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()


def openalex(query: str) -> dict:
    params = urllib.parse.urlencode({
        "search": query,
        "per-page": 50,
        "filter": f"from_publication_date:{DATE_START},to_publication_date:{DATE_END},title_and_abstract.search:" + query,
        "select": "id,doi,title,publication_year,type,authorships,primary_location,open_access,biblio",
    })
    data = json.loads(get("https://api.openalex.org/works?" + params))
    return {"matched_total": data["meta"]["count"], "results": data["results"]}


def crossref(query: str) -> dict:
    params = urllib.parse.urlencode({
        "query.bibliographic": query,
        "filter": f"from-pub-date:{DATE_START},until-pub-date:{DATE_END}",
        "rows": 50,
        "select": "DOI,title,author,published,type,URL,container-title,abstract",
    })
    data = json.loads(get("https://api.crossref.org/works?" + params))["message"]
    return {"matched_total": data["total-results"], "results": data["items"]}


def arxiv(query: str) -> dict:
    search = ARXIV_QUERIES[next(k for k, v in QUERIES.items() if v == query)]
    params = urllib.parse.urlencode({"search_query": search, "start": 0, "max_results": 50, "sortBy": "relevance", "sortOrder": "descending"})
    root = ET.fromstring(get("https://export.arxiv.org/api/query?" + params))
    ns = {"a": "http://www.w3.org/2005/Atom"}
    results = []
    for node in root.findall("a:entry", ns):
        authors = [x.text for x in node.findall("a:author/a:name", ns)]
        results.append({
            "id": node.findtext("a:id", default="", namespaces=ns),
            "title": " ".join(node.findtext("a:title", default="", namespaces=ns).split()),
            "summary": " ".join(node.findtext("a:summary", default="", namespaces=ns).split()),
            "published": node.findtext("a:published", default="", namespaces=ns),
            "authors": authors,
        })
    date_filtered = [x for x in results if DATE_START <= x.get("published", "")[:10] <= DATE_END]
    return {"matched_total": int(root.findtext("{http://a9.com/-/spec/opensearch/1.1/}totalResults", default=str(len(results)))), "api_records_returned": len(results), "results": date_filtered, "query_syntax": search, "date_filter_applied_locally": True}


def norm_title(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sources = {"OpenAlex": openalex, "Crossref": crossref, "arXiv": arxiv}
    raw = {}
    for source, fn in sources.items():
        raw[source] = {}
        for key, query in QUERIES.items():
            print(f"Searching {source}: {key}", flush=True)
            raw[source][key] = {"query": query, **fn(query)}
            time.sleep(0.35)
    (OUT / "raw-results.json").write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    candidates = {}
    for source, query_groups in raw.items():
        for query_key, group in query_groups.items():
            for item in group["results"]:
                title_value = item.get("title", "")
                title = title_value[0] if isinstance(title_value, list) and title_value else title_value
                if not title:
                    continue
                doi = (item.get("doi") or item.get("DOI") or "").lower().replace("https://doi.org/", "")
                key = "doi:" + doi if doi else "title:" + norm_title(title)
                record = candidates.setdefault(key, {"doi": doi or None, "title": title, "sources": [], "queries": [], "records": []})
                record["sources"].append(source)
                record["queries"].append(query_key)
                record["records"].append(item)
    for record in candidates.values():
        record["sources"] = sorted(set(record["sources"]))
        record["queries"] = sorted(set(record["queries"]))
    result = {
        "searched_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "date_range": {"from": DATE_START, "through": DATE_END},
        "databases": list(sources),
        "queries": QUERIES,
        "search_counts": {
            source: {
                key: {
                    "matched_total": group["matched_total"],
                    "api_records_returned": group.get("api_records_returned", len(group["results"])),
                    "records_after_date_filter": len(group["results"]),
                }
                for key, group in groups.items()
            }
            for source, groups in raw.items()
        },
        "deduplicated_candidate_count": len(candidates),
        "candidates": sorted(candidates.values(), key=lambda x: x["title"].lower()),
        "limitations": ["Discovery search, not a completed systematic review.", "Search APIs rank and index records differently; query totals are not screening counts.", "The arXiv API returned at most 50 relevance-ranked results per query before local date filtering.", "Title/abstract screening and backward/forward citation chasing must be recorded manually.", "OpenAlex title/abstract search and arXiv all-field token query are approximate translations of the concepts, not identical Boolean queries."],
    }
    (OUT / "search-manifest.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"search_counts": result["search_counts"], "deduplicated_candidate_count": len(candidates), "output": str(OUT)}, indent=2))


if __name__ == "__main__":
    main()
