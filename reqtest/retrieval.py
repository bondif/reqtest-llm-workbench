"""Small, transparent BM25-style retrieval for optional RAG examples."""
from __future__ import annotations

import math
import re
import ast
import warnings
from collections import Counter
from pathlib import Path

TOKEN_RE = re.compile(r"[a-zA-Z_][a-zA-Z_0-9]*|\d+(?:\.\d+)?")


def tokenize(text: str) -> list[str]:
    return [t.casefold() for t in TOKEN_RE.findall(text)]


class Retriever:
    def __init__(self, records):
        self.records = list(records)
        self.docs = [Counter(tokenize(row["requirement"])) for row in self.records]
        self.avg_len = sum(sum(doc.values()) for doc in self.docs) / max(1, len(self.docs))
        self.df = Counter(token for doc in self.docs for token in doc)

    def search(self, query: str, k: int = 3):
        terms = tokenize(query)
        scored = []
        n = max(1, len(self.docs))
        for i, doc in enumerate(self.docs):
            length = sum(doc.values())
            score = 0.0
            for term in terms:
                tf = doc.get(term, 0)
                if not tf:
                    continue
                idf = math.log(1 + (n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                score += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * length / max(1, self.avg_len)))
            if score:
                scored.append((score, self.records[i]))
        return [row for _, row in sorted(scored, key=lambda pair: pair[0], reverse=True)[:k]]


def retrieve_source(requirement: str, source_root: str | Path, *, k: int = 4,
                    max_chars: int = 12000) -> list[dict[str, str]]:
    """Retrieve bounded Python source spans without reference tests or mutant data.

    The caller supplies the application source tree. Parse failures and test files
    are skipped. Results include paths and line numbers for an auditable prompt.
    """
    root = Path(source_root).resolve()
    if not root.is_dir():
        raise ValueError(f"Source root does not exist: {root}")
    rows = []
    for path in sorted(root.rglob("*.py")):
        if len(rows) >= 2000:
            break
        if any(part in {".venv", "venv", "tests", "test", "__pycache__"}
               for part in path.relative_to(root).parts) or path.name.startswith("test_"):
            continue
        if path.stat().st_size > 250_000:
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", SyntaxWarning)
                tree = ast.parse(source)
        except SyntaxError:
            continue
        lines = source.splitlines()
        for node in tree.body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            candidates = [node]
            if isinstance(node, ast.ClassDef):
                candidates = [child for child in node.body if isinstance(
                    child, (ast.FunctionDef, ast.AsyncFunctionDef))]
            for candidate in candidates:
                start = min([d.lineno for d in candidate.decorator_list] + [candidate.lineno])
                snippet = "\n".join(lines[start - 1:candidate.end_lineno])
                if len(snippet) > max_chars:
                    continue
                rel = path.relative_to(root).as_posix()
                rows.append({"requirement": f"{rel} {node.name} {candidate.name} {snippet}" if
                             candidate is not node else f"{rel} {node.name} {snippet}",
                             "path": rel, "start_line": str(start), "source": snippet})
    selected = Retriever(rows).search(requirement, max(k * 8, k))
    route = re.search(r"(?<!\w)/(?:[a-zA-Z0-9_<>{}:.-]+/?)+", requirement)
    if route:
        route_text = route.group(0).rstrip("/")
        selected.sort(key=lambda row: (route_text in row["source"],
                                      route_text in row["path"]), reverse=True)
    output = []
    used = 0
    for row in selected:
        cost = len(row["source"]) + len(row["path"]) + 50
        if used + cost > max_chars:
            continue
        output.append({key: row[key] for key in ("path", "start_line", "source")})
        used += cost
        if len(output) >= k:
            break
    return output
