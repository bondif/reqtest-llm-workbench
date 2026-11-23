"""Traceable generation of Alloy instance tests from natural-language requirements.

Alloy solver support is optional and lives in evaluation adapters; this module
only builds prompts, calls an OpenAI-compatible inference client, and validates
structured output. It never stores model chain-of-thought.
"""
from __future__ import annotations

import json
import re
from typing import Any

ALLOY_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "requirement_id": {"type": "string"},
        "instances": {
            "type": "array", "minItems": 6, "maxItems": 6,
            "items": {
                "type": "object", "additionalProperties": False,
                "properties": {
                    "id": {"type": "string"},
                    "expect": {"type": "integer", "enum": [0, 1]},
                    "alloy_command": {"type": "string"},
                    "evidence": {"type": "string"},
                },
                "required": ["id", "expect", "alloy_command", "evidence"],
            },
        },
    },
    "required": ["requirement_id", "instances"],
}


class AlloyResponseValidationError(ValueError):
    """A local validation failure with safe response-shape and usage metadata."""

    def __init__(self, message: str, metadata: dict[str, Any], diagnostics: dict[str, Any]):
        super().__init__(message)
        self.metadata = metadata
        self.diagnostics = diagnostics


def normalize_alloy_command(command: str) -> str:
    """Decode literal JSON escape sequences accidentally returned inside code strings."""
    return command.replace("\\n", "\n").replace("\\t", "\t")


def build_alloy_prompt(
    requirement: str,
    requirement_id: str,
    model: str,
    *,
    previous_requirements: list[str] | None = None,
    primer: str = "",
    strategy: str = "traceable",
) -> str:
    """Build a no-CoT Alloy prompt with a fixed six-instance output contract.

    `basic` and `traceable` share the model, requirement, prior-requirement
    context, primer, and output schema. The traceable condition additionally
    requests requirement evidence per generated instance.
    """
    if strategy not in {"basic", "traceable"}:
        raise ValueError("Alloy strategy must be 'basic' or 'traceable'")
    if not requirement.strip() or not model.strip() or not requirement_id.strip():
        raise ValueError("requirement, requirement_id, and model are required")
    shared = (
        "Generate Alloy 6 `run` commands as positive and negative test instances "
        "for a natural-language requirement over the supplied model. Produce exactly "
        "three commands with expect 1 and three with expect 0. Each command must "
        "specify its scope, be self-contained, and represent one instance. Do not "
        "write a fact that formalizes the requirement. Do not output analysis or "
        "chain-of-thought. Return only a JSON object matching the supplied schema.\n\n"
        f"Output schema:\n{json.dumps(ALLOY_OUTPUT_SCHEMA, ensure_ascii=False)}\n\n"
        f"Alloy model:\n{model}\n\n"
        f"Earlier requirements for this model (context only):\n"
        f"{json.dumps(previous_requirements or [], ensure_ascii=False)}\n\n"
        f"Requirement ID: {requirement_id}\nRequirement: {requirement}"
    )
    if strategy == "traceable":
        shared += (
            "\nFor each instance, copy the requirement_id exactly and include a short, "
            "verbatim evidence quote from the current requirement in `evidence`. "
            "Keep the evidence specific to the behavior the instance exercises."
        )
    else:
        shared += (
            "\nCopy the requirement_id exactly. Set every `evidence` field to an empty string."
        )
    if primer.strip():
        return f"Alloy syntax and examples for format guidance (not facts about this task):\n{primer}\n\n{shared}"
    return shared


def validate_alloy_response(
    text: str, requirement_id: str, strategy: str, requirement: str | None = None,
) -> dict[str, Any]:
    """Parse and validate the structured six-instance response."""
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"model response is not JSON: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("requirement_id") != requirement_id:
        raise ValueError("response requirement_id does not match the input")
    cases = payload.get("instances")
    if not isinstance(cases, list) or len(cases) != 6:
        raise ValueError("response must contain exactly six instances")
    if any(not isinstance(case, dict) for case in cases):
        raise ValueError("each instance must be an object")
    ids = [case.get("id") for case in cases]
    if any(not isinstance(case_id, str) or not case_id.strip() for case_id in ids) or len(set(ids)) != 6:
        raise ValueError("instance IDs must be six unique non-empty strings")
    expects = [case.get("expect") for case in cases]
    if expects.count(1) != 3 or expects.count(0) != 3 or any(x not in (0, 1) for x in expects):
        raise ValueError("response must contain exactly three expect=1 and three expect=0 cases")
    for case in cases:
        command = case.get("alloy_command")
        evidence = case.get("evidence")
        if not isinstance(command, str) or not command.strip():
            raise ValueError("each instance needs a non-empty alloy_command")
        command = normalize_alloy_command(command)
        case["alloy_command"] = command
        if not re.search(r"\bexpect\s+([01])\s*$", command.strip()):
            raise ValueError(f"instance {case['id']} command must end with expect 0 or expect 1")
        expect_match = re.search(r"\bexpect\s+([01])\s*$", command.strip())
        if int(expect_match.group(1)) != case["expect"]:
            raise ValueError(f"instance {case['id']} expect field disagrees with command")
        if not isinstance(evidence, str):
            raise ValueError(f"instance {case['id']} evidence must be a string")
        if strategy == "traceable" and not evidence.strip():
            raise ValueError(f"instance {case['id']} is missing requirement evidence")
        if strategy == "traceable" and requirement is not None and norm_text(evidence) not in norm_text(requirement):
            raise ValueError(f"instance {case['id']} evidence is not a verbatim substring of the requirement")
        if strategy == "basic" and evidence.strip():
            raise ValueError(f"basic instance {case['id']} must leave evidence empty")
        if not re.search(r"\brun(?:\s+\w+)?\s*\{", command):
            raise ValueError(f"instance {case['id']} has no Alloy run command")
    payload["generated_test_code"] = "\n\n".join(case["alloy_command"].strip() for case in cases)
    return payload


def norm_text(text: str) -> str:
    """Normalize case and whitespace for lexical evidence-to-requirement checks."""
    return " ".join(text.casefold().split())


def generate_alloy_tests(
    client,
    requirement: str,
    requirement_id: str,
    model: str,
    *,
    previous_requirements: list[str] | None = None,
    primer: str = "",
    strategy: str = "traceable",
    temperature: float = 0.0,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Generate and validate six Alloy cases with a ChatCompletions-compatible client."""
    prompt = build_alloy_prompt(
        requirement, requirement_id, model,
        previous_requirements=previous_requirements, primer=primer, strategy=strategy,
    )
    text, metadata = client.generate(
        # Groq's JSON modes intermittently reject otherwise usable GPT-OSS
        # outputs. The prompt contains the contract; enforce it locally.
        prompt, temperature=temperature,
        system_prompt="You generate Alloy instance tests from requirements. Do not reveal chain-of-thought.",
    )
    try:
        parsed = json.loads(text)
        diagnostics = {
            "response_type": type(parsed).__name__,
            "top_level_keys": sorted(parsed.keys()) if isinstance(parsed, dict) else [],
            "instance_count": len(parsed.get("instances", [])) if isinstance(parsed, dict) and isinstance(parsed.get("instances"), list) else None,
            "finish_reason": metadata.get("finish_reason"),
            "command_tails": [str(x.get("alloy_command", ""))[-100:] for x in parsed.get("instances", [])]
                if isinstance(parsed, dict) and isinstance(parsed.get("instances"), list) else [],
        }
        return validate_alloy_response(text, requirement_id, strategy, requirement), metadata
    except (ValueError, json.JSONDecodeError) as exc:
        if isinstance(exc, AlloyResponseValidationError):
            raise
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            payload = None
        diagnostics = {
            "response_type": type(payload).__name__,
            "top_level_keys": sorted(payload.keys()) if isinstance(payload, dict) else [],
            "instance_count": len(payload.get("instances", [])) if isinstance(payload, dict) and isinstance(payload.get("instances"), list) else None,
            "finish_reason": metadata.get("finish_reason"),
            "command_tails": [str(x.get("alloy_command", ""))[-100:] for x in payload.get("instances", [])]
                if isinstance(payload, dict) and isinstance(payload.get("instances"), list) else [],
        }
        raise AlloyResponseValidationError(str(exc), metadata, diagnostics) from exc
