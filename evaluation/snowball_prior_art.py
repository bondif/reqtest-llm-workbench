#!/usr/bin/env python3
"""Collect backward/forward citation metadata for closest-work DOI seeds.

This is a discovery aid. Index results require title/abstract/full-text review;
they are not automatic inclusion decisions or evidence of citation relevance.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/literature/citation-snowball-2026-10-12.json"
SEEDS = {
    "APITestGenie": "10.1145/3793654.3793743",
    "RESTestBench": "10.48550/arXiv.2604.25862",
    "RESTifAI": "10.1145/3774748.3787598",
    "REST-at": "10.1145/3793654.3793746",
    "Req2REST-Guard": "10.1109/eitce70137.2026.11634323",
    "REAG": "10.1145/3832783.3834491",
    "RAGTAG": "10.1109/RE59067.2024.00031",
    "QRS-RAG-requirement-tests": "10.1109/QRS65678.2025.00022",
    "RAITG-v5": "10.5281/zenodo.20285103",
}


def get_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": "ReqTest-citation-snowball/1.0 (research metadata)"})
    with urlopen(request, timeout=25) as response:
        return json.load(response)


def crossref_seed(name: str, doi: str) -> dict:
    try:
        message = get_json(f"https://api.crossref.org/works/{quote(doi, safe='/')}")["message"]
    except (HTTPError, URLError, TimeoutError, KeyError, ValueError) as exc:
        return {"name": name, "doi": doi, "crossref_error": str(exc)}
    refs = message.get("reference", [])
    return {
        "name": name,
        "doi": doi,
        "title": message.get("title"),
        "publisher": message.get("publisher"),
        "container_title": message.get("container-title"),
        "published": message.get("published"),
        "reference_count": len(refs),
        "references": [
            {key: ref[key] for key in ("key", "DOI", "article-title", "author", "year", "volume-title") if key in ref}
            for ref in refs
        ],
    }


def openalex_seed(name: str, doi: str) -> dict:
    locator = quote(f"https://doi.org/{doi}", safe=":/")
    try:
        work = get_json(f"https://api.openalex.org/works/{locator}")
        work_id = work["id"].rsplit("/", 1)[-1]
        citations = get_json(
            f"https://api.openalex.org/works?filter=cites:{work_id}&per-page=100&select=id,doi,title,publication_year"
        )
        return {
            "name": name,
            "doi": doi,
            "openalex_id": work.get("id"),
            "title": work.get("title"),
            "cited_by_count_reported": work.get("cited_by_count"),
            "citing_records_returned": citations.get("meta", {}).get("count"),
            "citing_records": [
                {key: item.get(key) for key in ("doi", "title", "publication_year", "id")}
                for item in citations.get("results", [])
            ],
        }
    except (HTTPError, URLError, TimeoutError, KeyError, ValueError) as exc:
        return {"name": name, "doi": doi, "openalex_error": str(exc)}


def main() -> None:
    records = []
    for name, doi in SEEDS.items():
        records.append({"crossref": crossref_seed(name, doi), "openalex": openalex_seed(name, doi)})
        time.sleep(0.15)
    output = {
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "Backward/forward citation discovery for direct-overlap seed works.",
        "sources": ["Crossref Works API", "OpenAlex Works API"],
        "limits": [
            "Index coverage is incomplete and references may be missing or incorrect.",
            "Citing records are candidates only; titles, abstracts, and artifacts need screening.",
            "Returned citation counts do not establish relevance, quality, or priority.",
        ],
        "records": records,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUT), "seed_count": len(records)}))


if __name__ == "__main__":
    main()
