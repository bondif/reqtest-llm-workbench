from __future__ import annotations

import json
import time
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(__file__).with_name(f"openalex-search-{date.today().isoformat()}.json")
QUERIES = [
    "natural language requirements executable REST API tests LLM",
    "LLM requirements-based software testing mutation testing requirements",
    "LLM generated test generation cost budget checkpoint recovery",
    "REST API test generation OpenAPI RAG LLM execution feedback",
]
SELECT = ",".join(
    [
        "id",
        "doi",
        "title",
        "publication_year",
        "publication_date",
        "type",
        "cited_by_count",
        "primary_location",
        "open_access",
    ]
)


def main() -> None:
    searches = []
    for index, query in enumerate(QUERIES):
        params = urlencode(
            {
                "search": query,
                "filter": "from_publication_date:2024-01-01",
                "per-page": 50,
                "sort": "publication_date:desc",
                "select": SELECT,
            }
        )
        request = Request(
            f"https://api.openalex.org/works?{params}",
            headers={"User-Agent": "ReqTestResearchAudit/1.0"},
        )
        with urlopen(request, timeout=60) as response:
            payload = json.load(response)
        searches.append(
            {
                "query": query,
                "count": payload.get("meta", {}).get("count"),
                "returned": len(payload.get("results", [])),
                "results": payload.get("results", []),
            }
        )
        if index < len(QUERIES) - 1:
            time.sleep(1)
    seen = set()
    unique = 0
    for search in searches:
        for work in search["results"]:
            work_id = work.get("id")
            if work_id not in seen:
                seen.add(work_id)
                unique += 1
    report = {
        "searched_at": date.today().isoformat(),
        "database": "OpenAlex Works API",
        "publication_date_filter": "2024-01-01 onward",
        "sort": "publication_date descending",
        "per_query_limit": 50,
        "unique_work_ids": unique,
        "queries": searches,
    }
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "unique_work_ids": unique,
                      "queries": [{"query": x["query"], "count": x["count"],
                                   "returned": x["returned"]} for x in searches]}, indent=2))


if __name__ == "__main__":
    main()
