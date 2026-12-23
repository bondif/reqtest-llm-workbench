"""OpenAI-compatible and Ollama inference adapters; no training code exists."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid
import urllib.error
import urllib.request
from urllib.parse import urlparse
from contextlib import contextmanager
from functools import wraps

GROQ_MODEL_PRICING = {
    # Current published non-cached Groq rates (USD per million tokens).
    # https://console.groq.com/docs/models
    "openai/gpt-oss-120b": (0.33, 0.71),
    "openai/gpt-oss-20b": (0.17, 0.36),
    # Groq published Qwen 3.8 27B pricing, checked 2026-10-11.
    "qwen/qwen3.8-27b": (0.80, 4.00),
}
GROQ_MODEL_LEDGER = {
    "openai/gpt-oss-120b": "results/groq-budget-ledger.json",
    "openai/gpt-oss-20b": "results/groq-budget-ledger-20b.json",
    "qwen/qwen3.8-27b": "results/groq-budget-ledger-qwen38.json",
}


class InferenceError(RuntimeError):
    pass


class ProviderHTTPError(InferenceError):
    """An explicit non-success HTTP response from the inference endpoint."""

    def __init__(self, status_code: int, detail: str = ""):
        self.status_code = status_code
        suffix = f" ({detail})" if detail else ""
        super().__init__(f"Inference request returned HTTP {status_code}{suffix}")


@contextmanager
def _budget_file_lock(project_ledger: Path):
    """Serialize budget check, inference, and ledger commit across processes."""
    lock_path = project_ledger.with_suffix(project_ledger.suffix + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    handle = lock_path.open("a+b")
    try:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    finally:
        handle.close()


def _serialize_budgeted_calls(method):
    @wraps(method)
    def wrapped(self, *args, **kwargs):
        if self.max_cost_usd is None:
            return method(self, *args, **kwargs)
        with _budget_file_lock(self.project_budget_ledger):
            self._refresh_budget_ledgers()
            return method(self, *args, **kwargs)
    return wrapped


class ChatCompletions:
    def __init__(self, model: str, base_url: str | None = None, api_key: str | None = None, timeout: int = 120,
                 max_cost_usd: float | None = None, max_completion_tokens: int = 8192):
        self.model = model
        configured_url = os.getenv("REQTEST_BASE_URL")
        if not base_url and not configured_url:
            configured_url = "https://api.groq.com/openai/v1" if os.getenv("GROQ_API_KEY") else "http://localhost:11434/v1"
        self.base_url = (base_url or configured_url or "http://localhost:11434/v1").rstrip("/")
        endpoint_host = urlparse(self.base_url).hostname
        endpoint_key = (os.getenv("GROQ_API_KEY") if endpoint_host == "api.groq.com" else
                        os.getenv("OPENAI_API_KEY") if endpoint_host == "api.openai.com" else None)
        self.api_key = api_key or os.getenv("REQTEST_API_KEY") or endpoint_key or "ollama"
        self.timeout = timeout
        self.max_cost_usd = max_cost_usd
        self.max_completion_tokens = max_completion_tokens
        self.spent_usd = 0.0
        self.project_spent_usd = 0.0
        self.input_cost_per_million = self.output_cost_per_million = None
        if max_cost_usd is not None:
            if endpoint_host != "api.groq.com" or model not in GROQ_MODEL_PRICING:
                supported = ", ".join(sorted(GROQ_MODEL_PRICING))
                raise ValueError(f"A hard cost cap is supported only for Groq models {supported}; verify pricing before using another model")
            # Use Groq's published non-cached rates. Fail closed for other
            # models rather than implying an unknown-cost cap.
            self.input_cost_per_million, self.output_cost_per_million = GROQ_MODEL_PRICING[model]
            self.project_budget_limit_usd = min(20.0, float(os.getenv("REQTEST_PROJECT_COST_LIMIT_USD", "20")))
            self.budget_ledger = Path(os.getenv(
                "REQTEST_BUDGET_LEDGER", GROQ_MODEL_LEDGER.get(model, "results/groq-budget-ledger.json")))
            self.project_budget_ledger = Path(os.getenv("REQTEST_TOTAL_BUDGET_LEDGER", "results/groq-budget-total.json"))
            if self.budget_ledger.exists():
                ledger = json.loads(self.budget_ledger.read_text(encoding="utf-8"))
                if ledger.get("model") != model:
                    raise ValueError(f"Budget ledger {self.budget_ledger} belongs to a different model; choose a separate ledger")
                self.spent_usd = float(ledger.get("total_cost_usd", 0.0))
            project_recorded = 0.0
            self.pending_project_reservations_usd = 0.0
            self.pending_model_reservations_usd = 0.0
            if self.project_budget_ledger.exists():
                project_record = json.loads(self.project_budget_ledger.read_text(encoding="utf-8"))
                project_recorded = float(project_record.get("total_cost_usd", 0.0))
                for reservation in project_record.get("pending_reservations", []):
                    amount = float(reservation.get("reserved_usd", 0.0))
                    self.pending_project_reservations_usd += amount
                    if reservation.get("model") == model:
                        self.pending_model_reservations_usd += amount
            # A model-ledger commit can succeed before a project-ledger commit
            # fails. Also include manually recorded provider spend that did not
            # pass through this client. The higher total is the safe cap floor.
            self.project_spent_usd = max(project_recorded, self._sum_model_ledger_spend()) + self.pending_project_reservations_usd

    @_serialize_budgeted_calls
    def generate(self, prompt: str, temperature: float = 0.0, json_mode: bool = False,
                 json_schema: dict | None = None, system_prompt: str | None = None,
                 reasoning_effort: str | None = None):
        messages = ([{"role": "system", "content": system_prompt}] if system_prompt else [])
        messages.append({"role": "user", "content": prompt})
        request_body = {"model": self.model, "messages": messages, "temperature": temperature}
        if reasoning_effort is not None:
            supported_reasoning = (
                {"low", "medium", "high"} if self.model in {"openai/gpt-oss-20b", "openai/gpt-oss-120b"}
                else {"none", "default", "low", "medium", "high"} if self.model == "qwen/qwen3.8-27b"
                else set()
            )
            if reasoning_effort not in supported_reasoning:
                supported = ", ".join(sorted(supported_reasoning)) or "none"
                raise ValueError(f"reasoning_effort for {self.model} must be one of: {supported}")
            request_body["reasoning_effort"] = reasoning_effort
        if json_schema and urlparse(self.base_url).hostname == "api.groq.com":
            request_body["response_format"] = {"type": "json_schema", "json_schema": {
                "name": "reqtest_output", "strict": True, "schema": json_schema}}
        elif json_mode and urlparse(self.base_url).hostname == "api.groq.com":
            request_body["response_format"] = {"type": "json_object"}
        if self.max_cost_usd is not None:
            # UTF-8 bytes are a conservative upper bound for prompt tokens. Reserve
            # the full output allowance before sending the request.
            input_bytes = sum(len(message["content"].encode("utf-8")) for message in messages)
            reserve = (input_bytes * self.input_cost_per_million
                       + self.max_completion_tokens * self.output_cost_per_million) / 1_000_000
            if self.spent_usd + self.pending_model_reservations_usd + reserve > self.max_cost_usd:
                raise InferenceError(f"Cost cap would be exceeded; refusing request (spent=${self.spent_usd + self.pending_model_reservations_usd:.6f}, reserved=${reserve:.6f}, cap=${self.max_cost_usd:.2f})")
            project_cap = self.project_budget_limit_usd
            if self.project_spent_usd + reserve > project_cap:
                raise InferenceError(f"Project-wide Groq budget would be exceeded; refusing request (spent=${self.project_spent_usd:.6f}, reserved=${reserve:.6f}, cap=${project_cap:.2f})")
            request_body["max_completion_tokens"] = self.max_completion_tokens
            reservation_id = uuid.uuid4().hex
            self._persist_project_reservation(reservation_id, reserve)
            self.pending_project_reservations_usd += reserve
            self.pending_model_reservations_usd += reserve
            self.project_spent_usd += reserve
        body = json.dumps(request_body).encode()
        started = time.perf_counter()
        try:
            if sys.platform == "win32" and shutil.which("curl.exe"):
                payload = self._generate_with_curl(body)
            else:
                request = urllib.request.Request(self.base_url + "/chat/completions", data=body, headers={
                    "Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"
                })
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read())
        except urllib.error.HTTPError as exc:
            if self.max_cost_usd is not None and exc.code in {401, 403}:
                self._release_rejected_reservation(reservation_id, reserve)
                raise InferenceError(
                    f"Provider denied the inference request with HTTP {exc.code}; "
                    "the reservation was released because no completion was returned"
                ) from exc
            if self.max_cost_usd is not None:
                raise InferenceError(
                    f"Inference request outcome is uncertain; retaining the ${reserve:.6f} project-budget reservation. "
                    f"Request failed at {self.base_url}: HTTP Error {exc.code}"
                ) from exc
            raise InferenceError(f"Inference request returned HTTP {exc.code} from {self.base_url}") from exc
        except ProviderHTTPError as exc:
            if self.max_cost_usd is not None and exc.status_code in {401, 403}:
                self._release_rejected_reservation(reservation_id, reserve)
                raise InferenceError(
                    f"Provider denied the inference request with HTTP {exc.status_code}; "
                    "the reservation was released because no completion was returned"
                ) from exc
            if self.max_cost_usd is not None:
                raise InferenceError(
                    f"Inference request outcome is uncertain; retaining the ${reserve:.6f} project-budget reservation. "
                    f"Request failed at {self.base_url}: {exc}"
                ) from exc
            raise
        except Exception as exc:
            if self.max_cost_usd is not None:
                raise InferenceError(
                    f"Inference request outcome is uncertain; retaining the ${reserve:.6f} project-budget reservation. "
                    f"Request failed at {self.base_url}: {exc}"
                ) from exc
            if isinstance(exc, InferenceError):
                raise
            if isinstance(exc, (urllib.error.URLError, TimeoutError, json.JSONDecodeError)):
                raise InferenceError(f"Inference request failed at {self.base_url}: {exc}") from exc
            raise
        try:
            text = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise InferenceError("Provider response did not contain choices[0].message.content") from exc
        usage = payload.get("usage", {})
        if self.max_cost_usd is not None:
            prompt_tokens = int(usage.get("prompt_tokens", 0))
            completion_tokens = int(usage.get("completion_tokens", 0))
            if not prompt_tokens and not completion_tokens:
                raise InferenceError(
                    f"Provider returned no token usage; retaining the ${reserve:.10f} project-budget reservation "
                    "and refusing to continue under a hard cost cap"
                )
            self.spent_usd += (prompt_tokens * self.input_cost_per_million
                               + completion_tokens * self.output_cost_per_million) / 1_000_000
            actual_cost = (prompt_tokens * self.input_cost_per_million
                           + completion_tokens * self.output_cost_per_million) / 1_000_000
            self.project_spent_usd += actual_cost
            self.budget_ledger.parent.mkdir(parents=True, exist_ok=True)
            ledger = {"model": self.model, "provider": "Groq", "total_cost_usd": round(self.spent_usd, 10),
                      "input_cost_per_million_usd": self.input_cost_per_million,
                      "output_cost_per_million_usd": self.output_cost_per_million,
                      "input_tokens": prompt_tokens, "completion_tokens": completion_tokens}
            if self.budget_ledger.exists():
                previous = json.loads(self.budget_ledger.read_text(encoding="utf-8"))
                ledger["input_tokens"] += int(previous.get("input_tokens", 0))
                ledger["completion_tokens"] += int(previous.get("completion_tokens", 0))
                for key in ("external_groq_cost_usd", "external_cost_source"):
                    if key in previous:
                        ledger[key] = previous[key]
            temporary = self.budget_ledger.with_suffix(self.budget_ledger.suffix + ".tmp")
            temporary.write_text(json.dumps(ledger, indent=2), encoding="utf-8")
            # Windows antivirus/indexing and concurrent readers can briefly
            # deny replacement of an existing ledger. Retry without dropping
            # the provider response or allowing an unrecorded next request.
            for attempt in range(5):
                try:
                    temporary.replace(self.budget_ledger)
                    break
                except PermissionError:
                    if attempt == 4:
                        raise InferenceError(
                            f"Provider response received but budget ledger could not be committed: {self.budget_ledger}"
                        )
                    time.sleep(0.05 * (2 ** attempt))
            self._settle_project_reservation(reservation_id, actual_cost)
            self.pending_project_reservations_usd -= reserve
            self.pending_model_reservations_usd -= reserve
            self.project_spent_usd = self.project_spent_usd - reserve + actual_cost
            if self.spent_usd > self.max_cost_usd:
                raise InferenceError("Provider usage exceeded the configured cost cap; stopping further requests")
        return text, {"latency_seconds": time.perf_counter() - started, "usage": usage,
                      "finish_reason": payload.get("choices", [{}])[0].get("finish_reason"),
                      "message_fields": sorted(payload.get("choices", [{}])[0].get("message", {}).keys()),
                      "reasoning_effort": reasoning_effort,
                      "json_mode": bool((json_mode or json_schema) and urlparse(self.base_url).hostname == "api.groq.com"),
                      "json_schema": bool(json_schema and urlparse(self.base_url).hostname == "api.groq.com"),
                      "estimated_cost_usd": ((int(usage.get("prompt_tokens", 0)) * self.input_cost_per_million
                                               + int(usage.get("completion_tokens", 0)) * self.output_cost_per_million) / 1_000_000
                                              if self.max_cost_usd is not None else None)}

    def _refresh_budget_ledgers(self) -> None:
        """Reload latest spend while holding the shared project budget lock."""
        if self.budget_ledger.exists():
            ledger = json.loads(self.budget_ledger.read_text(encoding="utf-8"))
            if ledger.get("model") != self.model:
                raise ValueError(f"Budget ledger {self.budget_ledger} belongs to a different model; choose a separate ledger")
            self.spent_usd = float(ledger.get("total_cost_usd", 0.0))
        project_recorded = 0.0
        self.pending_project_reservations_usd = 0.0
        self.pending_model_reservations_usd = 0.0
        if self.project_budget_ledger.exists():
            project_record = json.loads(self.project_budget_ledger.read_text(encoding="utf-8"))
            project_recorded = float(project_record.get("total_cost_usd", 0.0))
            for reservation in project_record.get("pending_reservations", []):
                amount = float(reservation.get("reserved_usd", 0.0))
                self.pending_project_reservations_usd += amount
                if reservation.get("model") == self.model:
                    self.pending_model_reservations_usd += amount
        self.project_spent_usd = max(project_recorded, self._sum_model_ledger_spend()) + self.pending_project_reservations_usd

    def _persist_project_reservation(self, reservation_id: str, reserve_usd: float) -> None:
        """Durably reserve a request's worst-case cost before sending it."""
        ledger = self._read_project_budget_ledger()
        ledger.setdefault("provider", "Groq")
        ledger.setdefault("budget_limit_usd", self.project_budget_limit_usd)
        ledger.setdefault("source_ledgers", [Path(p).name for p in GROQ_MODEL_LEDGER.values()])
        ledger.setdefault("total_cost_usd", round(self.project_spent_usd - self.pending_project_reservations_usd, 10))
        reservations = list(ledger.get("pending_reservations", []))
        reservations.append({"id": reservation_id, "model": self.model, "reserved_usd": round(reserve_usd, 10)})
        ledger["pending_reservations"] = reservations
        self._write_project_budget_ledger(ledger, "Could not persist Groq budget reservation")

    def _settle_project_reservation(self, reservation_id: str, actual_cost_usd: float) -> None:
        """Replace a durable reservation with the provider-reported charge."""
        ledger = self._read_project_budget_ledger()
        reservations = list(ledger.get("pending_reservations", []))
        found = any(item.get("id") == reservation_id for item in reservations)
        if not found:
            raise InferenceError("Provider response received but its project budget reservation is missing")
        ledger["pending_reservations"] = [item for item in reservations if item.get("id") != reservation_id]
        ledger["total_cost_usd"] = round(float(ledger.get("total_cost_usd", 0.0)) + actual_cost_usd, 10)
        self._write_project_budget_ledger(ledger, "Provider response received but project budget ledger could not be committed")

    def _release_rejected_reservation(self, reservation_id: str, reserve_usd: float) -> None:
        """Release a reservation for authorization denial with no completion."""
        self._settle_project_reservation(reservation_id, 0.0)
        self.pending_project_reservations_usd -= reserve_usd
        self.pending_model_reservations_usd -= reserve_usd
        self.project_spent_usd -= reserve_usd

    def _read_project_budget_ledger(self) -> dict:
        if self.project_budget_ledger.exists():
            return json.loads(self.project_budget_ledger.read_text(encoding="utf-8"))
        return {"provider": "Groq", "total_cost_usd": round(self.project_spent_usd - self.pending_project_reservations_usd, 10),
                "budget_limit_usd": self.project_budget_limit_usd,
                "source_ledgers": [Path(p).name for p in GROQ_MODEL_LEDGER.values()]}

    def _write_project_budget_ledger(self, ledger: dict, error_message: str) -> None:
        self.project_budget_ledger.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.project_budget_ledger.with_suffix(self.project_budget_ledger.suffix + ".tmp")
        with temporary.open("w", encoding="utf-8") as handle:
            json.dump(ledger, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        for attempt in range(5):
            try:
                temporary.replace(self.project_budget_ledger)
                return
            except PermissionError as exc:
                if attempt == 4:
                    raise InferenceError(f"{error_message}: {self.project_budget_ledger}") from exc
                time.sleep(0.05 * (2 ** attempt))

    def _sum_model_ledger_spend(self) -> float:
        """Sum known model and explicitly recorded external Groq costs."""
        total = 0.0
        project_parent = self.project_budget_ledger.resolve().parent
        paths = {
            Path(p).resolve() for p in GROQ_MODEL_LEDGER.values()
            if Path(p).resolve().parent == project_parent
        }
        # A caller may explicitly place the active model ledger separately.
        paths.add(self.budget_ledger.resolve())
        for path in paths:
            if path.exists():
                ledger = json.loads(path.read_text(encoding="utf-8"))
                total += float(ledger.get("total_cost_usd", 0.0))
                total += float(ledger.get("external_groq_cost_usd", 0.0))
        return total

    def _generate_with_curl(self, body: bytes):
        """Use Windows curl for HTTPS; it follows the host's configured proxy path."""
        headers = ["--header", "Content-Type: application/json"]
        env = os.environ.copy()
        if self.api_key != "ollama":
            # Keep credentials in the child environment, never in curl's argv.
            env["REQTEST_CURL_AUTH"] = self.api_key
            headers += ["--variable", "%REQTEST_CURL_AUTH", "--expand-header",
                        "Authorization: Bearer {{REQTEST_CURL_AUTH}}"]
        command = [shutil.which("curl.exe") or "curl.exe", "--silent", "--show-error",
                   "--max-time", str(self.timeout), *headers, "--data-binary", "@-",
                   "--write-out", "\nREQTEST_HTTP_STATUS:%{http_code}", self.base_url + "/chat/completions"]
        try:
            result = subprocess.run(command, input=body, capture_output=True, timeout=self.timeout + 5, env=env)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise InferenceError(f"Inference request failed at {self.base_url}: {type(exc).__name__}") from exc
        output = result.stdout.decode("utf-8", errors="replace")
        response_body, marker, status_text = output.rpartition("\nREQTEST_HTTP_STATUS:")
        if not marker:
            raise InferenceError(f"Inference transport returned no HTTP status (curl exit {result.returncode})")
        try:
            status = int(status_text.strip())
        except ValueError as exc:
            raise InferenceError("Inference transport returned an invalid HTTP status") from exc
        if not 200 <= status < 300:
            detail = ""
            try:
                error = json.loads(response_body).get("error", {})
                if isinstance(error, dict):
                    safe = {key: str(error[key])[:160] for key in ("type", "code", "message") if error.get(key)}
                    if safe:
                        detail = " (" + ", ".join(f"{k}={v}" for k, v in safe.items()) + ")"
            except (json.JSONDecodeError, AttributeError, TypeError):
                pass
            raise ProviderHTTPError(status, detail) from None
        try:
            return json.loads(response_body)
        except json.JSONDecodeError as exc:
            raise InferenceError("Inference provider returned invalid JSON") from exc
