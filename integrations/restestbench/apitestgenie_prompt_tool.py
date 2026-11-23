"""APITestGenie-prompt-derived RESTestBench baseline (pytest adaptation).

This is not the APITestGenie system: it reuses the public replication
package's prompt templates, changes its output language to pytest, and runs the
result through RESTestBench's official executor. See the frozen protocol.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request

from reqtest.llm import ChatCompletions


MODEL = "openai/gpt-oss-20b"


def _project_root() -> Path:
    configured = os.getenv("REQTEST_PROJECT_ROOT")
    return Path(configured).resolve() if configured else Path(__file__).resolve().parents[2]


def _prompt_source() -> Path:
    return _project_root() / "integrations" / "apitestgenie" / "src" / "generate.py"


def _templates() -> tuple[str, str, str]:
    module = ast.parse(_prompt_source().read_text(encoding="utf-8"))
    cls = next(node for node in module.body if isinstance(node, ast.ClassDef) and node.name == "Generate")
    wanted = {"test_example", "default_system_prompt", "default_user_prompt"}
    values = {}
    for node in cls.body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name) and node.targets[0].id in wanted):
            values[node.targets[0].id] = ast.literal_eval(node.value)
    if values.keys() != wanted:
        raise RuntimeError("Pinned APITestGenie prompt constants were not found")
    return values["test_example"], values["default_system_prompt"], values["default_user_prompt"]


class APITestGeniePromptTool:
    test_file_name = "test.py"
    INTERACTIVE = False

    def __init__(self) -> None:
        self.model_id = MODEL
        self.client = None

    def get_test_command(self, test_file_path: str) -> str:
        return f'"{sys.executable}" -m pytest "{test_file_path}" -v --tb=short'

    def _client(self) -> ChatCompletions:
        if self.client is None:
            cap = float(os.getenv("REQTEST_MAX_COST_USD", "1.0"))
            self.client = ChatCompletions(
                MODEL,
                max_cost_usd=cap,
                timeout=int(os.getenv("REQTEST_INFERENCE_TIMEOUT_SECONDS", "120")),
                max_completion_tokens=int(os.getenv("REQTEST_MAX_COMPLETION_TOKENS", "4096")),
            )
        return self.client

    @staticmethod
    def _pytest_example() -> str:
        return '''import requests

def test_requirement_behavior():
    response = requests.get("{base_url}/path", timeout=20)
    assert response.status_code == 200
'''

    @staticmethod
    def _effective_spec(spec_path: str, service_base_url: str) -> str:
        try:
            spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return "{}"
        if isinstance(spec, dict):
            spec["servers"] = [{"url": service_base_url}]
        return json.dumps(spec, ensure_ascii=False, separators=(",", ":"))

    def generate_test(
        self,
        scenario_description: str,
        test_file_path: str,
        test_dir_path: str,
        spec_path: str,
        reset_script_path: str,
        service_base_url: str = "http://127.0.0.1:8000",
    ) -> float:
        # RESTestBench's Windows-hosted runner and its reference adapters use
        # IPv4 loopback. In a Windows-to-WSL run, `localhost` can first resolve
        # to unreachable IPv6 and add several seconds to each requests call.
        # Normalize the benchmark's localhost URL before health checking and
        # prompt construction so the generated suite uses the same route as
        # ReqTest and RESTestBench golden tests.
        service_base_url = service_base_url.replace("localhost", "127.0.0.1")

        # The official runner can continue after a failed Docker health check.
        # Gate here as well so an unavailable target never triggers paid
        # inference for a run that cannot produce an execution result.
        try:
            request = urllib.request.Request(service_base_url.rstrip("/") + "/docs")
            with urllib.request.urlopen(request, timeout=3) as response:
                if response.status != 200:
                    raise RuntimeError(f"Target health probe returned HTTP {response.status}")
        except (OSError, urllib.error.URLError, TimeoutError) as error:
            raise RuntimeError("FastAPI target is unavailable; refusing inference before execution benchmark") from error

        _original_example, system_template, user_template = _templates()
        # Keep the published system/user prompt structure while changing only
        # the target language, example, and test libraries required by the
        # Python-only benchmark executor.
        system_template = (system_template.replace("TypeScript", "Python")
                           .replace("typescript", "python")
                           .replace("Axios", "requests")
                           .replace("axios", "requests")
                           .replace("Jest", "pytest")
                           .replace("jest", "pytest"))
        content = {
            "user_story": scenario_description,
            "api_specification": self._effective_spec(spec_path, service_base_url),
            "test_example": self._pytest_example(),
        }
        system_prompt = system_template.format(test_example=content["test_example"])
        user_prompt = user_template.format(**content)
        # The original user template has no server URL field; supply the exact
        # loopback address selected by RESTestBench's service manager.
        user_prompt += f"\nThe reachable service base URL is {service_base_url}. Use it for every request.\n"
        client = self._client()
        start_spend = client.spent_usd
        raw, metadata = client.generate(user_prompt, temperature=0.0, system_prompt=system_prompt)
        match = re.search(r"TEST\s*:\s*```(?:python|py)?\s*([\s\S]*?)```", raw, re.IGNORECASE)
        if match:
            code = match.group(1).strip()
        else:
            fallback = re.search(r"```(?:python|py)\s*([\s\S]*?)```", raw, re.IGNORECASE)
            code = fallback.group(1).strip() if fallback else ""

        output = Path(test_file_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(code + "\n", encoding="utf-8")
        audit = {
            "baseline": "APITestGenie public prompt adapted to Python/pytest; not the complete APITestGenie system",
            "prompt_source": str(_prompt_source()),
            "model": MODEL,
            "temperature": 0.0,
            "prompt_sha256": hashlib.sha256((system_prompt + "\0" + user_prompt).encode()).hexdigest(),
            "requirement_sha256": hashlib.sha256(scenario_description.encode()).hexdigest(),
            "spec_sha256": hashlib.sha256(Path(spec_path).read_bytes()).hexdigest(),
            "system_spec_sha256": hashlib.sha256(self._effective_spec(spec_path, service_base_url).encode()).hexdigest(),
            "service_base_url": service_base_url,
            "attempts": 1,
            "code_extracted": bool(code),
            "code_sha256": hashlib.sha256(code.encode()).hexdigest(),
            "usage": metadata.get("usage", {}),
            "latency_seconds": metadata.get("latency_seconds"),
        }
        output.with_suffix(".prompt-audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
        return round(client.spent_usd - start_spend, 10)


tool = APITestGeniePromptTool()
