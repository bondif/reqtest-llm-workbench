#!/usr/bin/env python3
"""Fetch DOI-registration metadata for the Req2REST-Guard source audit.

This records bibliographic metadata and publisher-deposited reference strings;
it does not authenticate the inaccessible publisher PDF or judge reference
relevance automatically.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
DOI = "10.1109/eitce70137.2026.11634323"
OUT = ROOT / "results/literature/req2restguard-crossref-audit-2026-10-12.json"


def get_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": "ReqTest-prior-art-audit/1.0 (research metadata check)"})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def main() -> None:
    response = get_json(f"https://api.crossref.org/works/{DOI}")
    message = response["message"]
    reference_fields = (
        "key", "DOI", "article-title", "author", "year", "volume-title", "unstructured"
    )
    record = {
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "source": f"https://api.crossref.org/works/{DOI}",
        "doi": message.get("DOI"),
        "title": message.get("title"),
        "publisher": message.get("publisher"),
        "container_title": message.get("container-title"),
        "published": message.get("published"),
        "page": message.get("page"),
        "author": message.get("author"),
        "link": message.get("link"),
        "reference_count": len(message.get("reference", [])),
        "references": [
            {field: ref[field] for field in reference_fields if field in ref}
            for ref in message.get("reference", [])
        ],
        "limits": [
            "Crossref metadata confirms a DOI registration, not the content or quality of the publisher PDF.",
            "Reference strings can be incomplete; no automatic relevance classification is applied.",
            "The accessible ResearchGate copy has a distinct ResearchGate DOI and is not treated as the publisher version.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUT), "doi": record["doi"], "reference_count": record["reference_count"]}))


if __name__ == "__main__":
    main()
