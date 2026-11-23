"""Dataset loading and reproducible, duplicate-resistant splitting."""
from __future__ import annotations

import csv
import hashlib
import json
import random
from pathlib import Path
from typing import Any, Iterable, Iterator

LANGUAGE_FIELDS = {
    "java": "unittest_java",
    "php": "unittest_php",
    "typescript": "unittest_js",
    "csharp": "unittest_csharp",
}
LANGUAGES = tuple(LANGUAGE_FIELDS)


def normalize_record(row: dict[str, Any], row_number: int = 0) -> dict[str, Any] | None:
    req = str(row.get("requirement", row.get("requirements", ""))).strip()
    if not req:
        return None
    rec = dict(row)
    rec["requirement"] = req
    rec["id"] = str(row.get("id") or hashlib.sha256(f"{req}\0{row_number}".encode()).hexdigest()[:12])
    return rec


def iter_records(path: str | Path) -> Iterator[dict[str, Any]]:
    """Stream JSONL, CSV, and Parquet data without holding the complete corpus in memory."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in {".jsonl", ".ndjson"}:
        with path.open(encoding="utf-8") as stream:
            for row_number, line in enumerate(stream):
                if line.strip():
                    row = normalize_record(json.loads(line), row_number)
                    if row is not None:
                        yield row
    elif suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows = payload if isinstance(payload, list) else payload.get("data", [])
        for row_number, record in enumerate(rows):
            row = normalize_record(record, row_number)
            if row is not None:
                yield row
    elif suffix == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as stream:
            for row_number, record in enumerate(csv.DictReader(stream)):
                row = normalize_record(record, row_number)
                if row is not None:
                    yield row
    elif suffix in {".parquet", ".pq"}:
        try:
            import pyarrow.parquet as pq
        except ImportError as exc:
            raise RuntimeError("Parquet input needs the optional dependency: pip install '.[data]'") from exc
        parquet = pq.ParquetFile(path)
        row_number = 0
        for batch in parquet.iter_batches(batch_size=512):
            for record in batch.to_pylist():
                row = normalize_record(record, row_number)
                row_number += 1
                if row is not None:
                    yield row
    else:
        raise ValueError(f"Unsupported dataset format: {suffix}")


def load_records(path: str | Path, limit: int | None = None) -> list[dict[str, Any]]:
    """Read supported formats into memory, optionally limiting the row count."""
    rows = []
    for row in iter_records(path):
        rows.append(row)
        if limit is not None and len(rows) >= limit:
            break
    return rows


def normalize(text: str) -> str:
    return " ".join(text.casefold().split())


def split_records(records: list[dict[str, Any]], seed: int = 42, test_fraction: float = 0.2):
    """Deterministically split by normalized requirement hash, keeping exact duplicates together."""
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between zero and one")
    train, test = [], []
    for row in records:
        destination = test if is_test_requirement(row["requirement"], seed, test_fraction) else train
        destination.append(row)
    if len(records) > 1 and not test:
        key = normalize(train[0]["requirement"])
        moved = [row for row in train if normalize(row["requirement"]) == key]
        train = [row for row in train if normalize(row["requirement"]) != key]
        test.extend(moved)
    return train, test


def is_test_requirement(requirement: str, seed: int, test_fraction: float) -> bool:
    key = f"{seed}\0{normalize(requirement)}".encode("utf-8")
    value = int.from_bytes(hashlib.sha256(key).digest()[:8], "big") / 2**64
    return value < test_fraction


def partition_for_benchmark(path: str | Path, seed: int, test_fraction: float, holdout_limit: int,
                            language: str, retrieval_corpus_size: int = 2000):
    """One-pass grouped partitioning with reservoir samples and a compact retrieval corpus."""
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between zero and one")
    rng = random.Random(seed)
    holdout, corpus = [], []
    test_seen = train_seen = corpus_seen = 0
    test_unique, train_unique = set(), set()
    ref_field = LANGUAGE_FIELDS.get(language.lower())
    if not ref_field:
        raise ValueError(f"Unsupported language {language!r}")
    for row in iter_records(path):
        req = row["requirement"]
        digest = hashlib.sha256(normalize(req).encode("utf-8")).digest()
        if is_test_requirement(req, seed, test_fraction):
            test_seen += 1; test_unique.add(digest)
            if holdout_limit <= 0 or len(holdout) < holdout_limit:
                holdout.append(row)
            else:
                index = rng.randrange(test_seen)
                if index < holdout_limit:
                    holdout[index] = row
        else:
            train_seen += 1; train_unique.add(digest)
            reference = str(row.get(ref_field, "") or "")
            if not reference:
                continue
            corpus_seen += 1
            compact = {"id": row["id"], "requirement": req, "reference_test": reference}
            if retrieval_corpus_size <= 0 or len(corpus) < retrieval_corpus_size:
                corpus.append(compact)
            else:
                index = rng.randrange(corpus_seen)
                if index < retrieval_corpus_size:
                    corpus[index] = compact
    if not test_seen or not train_seen:
        raise ValueError("The seeded split produced an empty partition; use a larger dataset or a different seed")
    return holdout, corpus, {"train_records": train_seen, "holdout_records_total": test_seen,
                             "train_unique_requirements": len(train_unique), "holdout_unique_requirements": len(test_unique)}


def stream_split(path: str | Path, outdir: str | Path, seed: int = 42, test_fraction: float = .2):
    """Write grouped train/test JSONL partitions without loading the dataset into memory."""
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between zero and one")
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    counts = {"train": 0, "test": 0}
    unique = {"train": set(), "test": set()}
    with (outdir / "train.jsonl").open("w", encoding="utf-8") as train_file, (outdir / "test.jsonl").open("w", encoding="utf-8") as test_file:
        for row in iter_records(path):
            name = "test" if is_test_requirement(row["requirement"], seed, test_fraction) else "train"
            target = test_file if name == "test" else train_file
            target.write(json.dumps(row, ensure_ascii=False) + "\n")
            counts[name] += 1
            unique[name].add(hashlib.sha256(normalize(row["requirement"]).encode("utf-8")).digest())
    if counts["test"] == 0 and counts["train"] > 1:
        raise ValueError("Hash split produced an empty test partition; use another seed or smaller fixture")
    return counts | {"train_unique_requirements": len(unique["train"]), "test_unique_requirements": len(unique["test"])}


def reference_test(row: dict[str, Any], language: str) -> str:
    key = LANGUAGE_FIELDS.get(language.lower())
    if not key:
        raise ValueError(f"Unsupported language {language!r}; choose one of {', '.join(LANGUAGES)}")
    return str(row.get(key, row.get("reference_test", "")) or "")


def dump_jsonl(rows: Iterable[dict[str, Any]], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
