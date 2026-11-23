#!/usr/bin/env python3
"""Fetch and fingerprint selected files from the pinned FullTeaching study.

The script records source evidence for a bounded operational audit. It does not
install or execute the upstream package and makes no LLM/API inference calls.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import zipfile
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
REPO = "giis-uniovi/retorch-llm-rp"
COMMIT = "d8cdb73769d6e45f8290d6f72078e3d90d8e01ff"
FILES = (
    "README.md",
    "LICENSE",
    "docs/Results-Summary.md",
    "llm-rp-expstudy/src/main/java/giis/retorch/llmrp/RQ1Experimentation.java",
    "llm-rp-expstudy/src/main/java/giis/retorch/llmrp/RQ2Experimentation.java",
    "llm-rp-expstudy/src/main/java/giis/retorch/llmrp/ExperimentationHelper.java",
    "llm-rp-expstudy/src/main/resources/input/inputUserRequirements_en.txt",
    "docs/Results-Summary.md",
    "docs/RQ1-TestScenarios-Baseline.md",
    "docs/RQ1-TestScenarios-GPT4o-FShot.md",
    "docs/RQ1-TestScenarios-GPT4o-CoT.md",
    "docs/RQ1-TestScenarios-GPT4o-mini-FShot.md",
    "docs/RQ1-TestScenarios-GPT4o-mini-CoT.md",
)
CACHE = ROOT / "data/cache/fullteaching-system-test-audit"
OUT = ROOT / "results/literature/fullteaching-source-audit-2026-10-12.json"
ZENODO_RECORD = "https://zenodo.org/api/records/13761150"


def main() -> None:
    observations = []
    for rel in FILES:
        target = CACHE / rel
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{rel}"
            request = Request(url, headers={"User-Agent": "ReqTest-source-audit/1.0"})
            with urlopen(request, timeout=30) as response:
                target.write_bytes(response.read())
        payload = target.read_bytes()
        observations.append({
            "path": rel,
            "cache_path": str(target.relative_to(ROOT)).replace("\\", "/"),
            "size_bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "url": f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{rel}",
        })

    helper = (CACHE / FILES[5]).read_text(encoding="utf-8")
    rq1 = (CACHE / FILES[3]).read_text(encoding="utf-8")
    rq2 = (CACHE / FILES[4]).read_text(encoding="utf-8")
    zenodo_request = Request(ZENODO_RECORD, headers={"User-Agent": "ReqTest-source-audit/1.0"})
    with urlopen(zenodo_request, timeout=30) as response:
        zenodo = json.load(response)
    zenodo_files = []
    for item in zenodo.get("files", []):
        target = CACHE / "zenodo" / item["key"]
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            file_request = Request(item["links"]["self"], headers={"User-Agent": "ReqTest-source-audit/1.0"})
            with urlopen(file_request, timeout=30) as response:
                target.write_bytes(response.read())
        payload = target.read_bytes()
        md5_match = item.get("checksum", "").removeprefix("md5:") == hashlib.md5(payload).hexdigest()
        members = []
        if target.suffix.lower() == ".zip":
            with zipfile.ZipFile(io.BytesIO(payload)) as archive:
                for info in archive.infolist():
                    if info.is_dir():
                        continue
                    member = {
                        "name": info.filename,
                        "size_bytes": info.file_size,
                        "crc32": f"{info.CRC:08x}",
                    }
                    try:
                        response_data = json.loads(archive.read(info).decode("utf-8"))
                        choices = response_data.get("choices", [])
                        member["response_json_valid"] = True
                        member["response_model"] = response_data.get("model")
                        member["choice_count"] = len(choices)
                        member["finish_reasons"] = [choice.get("finish_reason") for choice in choices]
                        member["prompt_tokens"] = response_data.get("usage", {}).get("prompt_tokens")
                        member["completion_tokens"] = response_data.get("usage", {}).get("completion_tokens")
                        member["response_characters"] = sum(
                            len(choice.get("message", {}).get("content") or "") for choice in choices
                        )
                    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
                        member["response_json_valid"] = False
                    members.append(member)
        zenodo_files.append({
            "key": item.get("key"),
            "size_bytes_metadata": item.get("size"),
            "downloaded_size_bytes": len(payload),
            "checksum_metadata": item.get("checksum"),
            "md5_matches_metadata": md5_match,
            "sha256": hashlib.sha256(payload).hexdigest(),
            "cache_path": str(target.relative_to(ROOT)).replace("\\", "/"),
            "members": members,
        })
    output = {
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "repository": f"https://github.com/{REPO}",
        "commit": COMMIT,
        "source_files": observations,
        "zenodo": {
            "record_id": zenodo.get("id"),
            "doi": zenodo.get("doi"),
            "title": zenodo.get("metadata", {}).get("title"),
            "license": zenodo.get("metadata", {}).get("license", {}).get("id"),
            "record_api": ZENODO_RECORD,
            "files": zenodo_files,
        },
        "source_observations": {
            "helper_fixed_openai_endpoint": "https://api.openai.com/v1/chat/completions" in helper,
            "helper_writes_output_after_response_read": helper.find("scanner.useDelimiter") < helper.find("putOutputToFile(RESOURCES_ROUTE")
                and "conn.getInputStream()" in helper,
            "helper_system_exit_on_io_or_uri_error": "System.exit(-1)" in helper,
            "helper_has_retry_text": any(term in helper.lower() for term in ("retry", "maxretry", "attempts")),
            "rq1_full_requirement_getter_call_count": rq1.count("exHelper.getUserRequirements()"),
            "rq1_send_call_count": rq1.count("exHelper.sendChatGPTRequest("),
            "rq2_iterates_named_test_cases": "for (int i = 0; i < testCases.length; i++)" in rq2,
            "rq2_calls_helper_per_processed_case": "exHelper.sendChatGPTRequest(prompt, model" in rq2,
            "helper_temperature_0_2": "data.put(\"temperature\", 0.2)" in helper,
            "helper_max_tokens_4000": "data.put(\"max_tokens\", 4000)" in helper,
        },
        "limits": [
            "Static source indicators are not an execution or failure-injection comparison.",
            "The package is OpenAI-specific in the inspected helper; a Groq adapter would be a modification.",
            "RQ1 batch and RQ2 per-case request granularities differ and must not be pooled as one comparable recovery unit.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUT),
        "commit": COMMIT,
        "files": len(observations),
        "zenodo_files": len(zenodo_files),
        "observations": output["source_observations"],
    }, indent=2))


if __name__ == "__main__":
    main()
