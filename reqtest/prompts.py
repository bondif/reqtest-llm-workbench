"""Prompt variants. The model is asked for concise evidence, never hidden CoT."""
import json

OUTPUT_SHAPE = {
    "requirement_id": "copy the provided ID exactly",
    "generated_test_code": "complete test source file in the requested language and test framework",
    "test_cases": [{
        "requirement_id": "copy the provided ID exactly", "id": "TC-1", "name": "short descriptive test name",
        "scenario": "behavior under test", "preconditions": [],
        "steps": ["action"], "expected_result": "observable outcome",
        "assertion": "specific condition a test should assert",
        "evidence": "short exact quote or close paraphrase from the requirement",
    }],
    "assumptions": [],
}

# Groq strict structured output requires every field to be required and every
# object to reject unknown properties. Keep this aligned with OUTPUT_SHAPE.
OUTPUT_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "requirement_id": {"type": "string"},
        "generated_test_code": {"type": "string"},
        "test_cases": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "properties": {
                "requirement_id": {"type": "string"}, "id": {"type": "string"},
                "name": {"type": "string"}, "scenario": {"type": "string"},
                "preconditions": {"type": "array", "items": {"type": "string"}},
                "steps": {"type": "array", "items": {"type": "string"}},
                "expected_result": {"type": "string"}, "assertion": {"type": "string"},
                "evidence": {"type": "string"},
            },
            "required": ["requirement_id", "id", "name", "scenario", "preconditions", "steps",
                         "expected_result", "assertion", "evidence"],
        }},
        "assumptions": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["requirement_id", "generated_test_code", "test_cases", "assumptions"],
}


FRAMEWORKS = {"java": "JUnit", "php": "PHPUnit", "typescript": "Jest", "csharp": "NUnit"}


def build_technique_prompt(requirement: str, requirement_id: str):
    """GHL-inspired first stage: identify test design techniques for one requirement."""
    return (
        "You are a software test designer. Given one requirement, list up to six applicable, "
        "named test design techniques (for example equivalence partitioning, boundary-value analysis, "
        "state transition, decision table, or error guessing). Choose only techniques justified by the "
        "requirement. Return a concise numbered list of technique names and the aspect each would test. "
        "Do not generate test cases, infer unstated behavior, or reveal hidden chain-of-thought.\n"
        f"Requirement ID: {requirement_id}\nRequirement: {requirement}"
    )


def build_prompt(requirement: str, requirement_id: str, language: str = "java", strategy: str = "traceable", examples=None,
                 techniques=None):
    language = language.lower()
    if language not in FRAMEWORKS:
        raise ValueError(f"Unsupported language {language!r}; choose one of {', '.join(FRAMEWORKS)}")
    framework = FRAMEWORKS[language]
    base = (
        f"You are a software test designer. Generate {framework} test source code and linked structured test specifications "
        f"for the {language} requirement below. Do not invent behavior that the requirement does not state; put unresolved details in assumptions. "
        "Return only one valid JSON object matching this schema (no markdown):\n"
        + json.dumps(OUTPUT_SHAPE, ensure_ascii=False)
        + f"\nRequirement ID: {requirement_id}\nRequirement: {requirement}"
    )
    if strategy == "basic":
        return (f"Generate test source code using {framework} and linked test cases for this requirement. "
                "Return the JSON object in the schema below.\n" + json.dumps(OUTPUT_SHAPE, ensure_ascii=False) +
                f"\nRequirement ID: {requirement_id}\nRequirement: {requirement}")
    if strategy in {"traceable", "cot", "rag", "contract", "ghl"}:
        if strategy == "ghl":
            if not techniques:
                raise ValueError("GHL-style generation requires output from its test-technique planning stage")
            base += (
                "\nUse the following LLM-generated test-design techniques as an explicit planning checklist. "
                "Generate only cases supported by the requirement; techniques are suggestions, not evidence. "
                "Preserve traceable requirement IDs and quote evidence directly from the requirement.\n"
                f"Test-design techniques:\n{techniques}"
            )
        if strategy == "contract":
            base += (
                "\nTreat any supplied API contract as binding: use only documented operations, paths, parameters, "
                "request fields, and response fields. Cover every explicit acceptance criterion and avoid tests "
                "for unrelated endpoints. For a create-then-read requirement, keep setup, creation, and read-back "
                "in one test so state is shared. If uniqueness is required and the contract permits a client-chosen "
                "identifier, set that identifier explicitly in the create payload (a unique name alone does not "
                "guarantee uniqueness) and use it consistently; otherwise use the identifier returned by the API. "
                "Add a bounded timeout to each HTTP request (for fetch, use AbortSignal.timeout; for Axios, use "
                "the timeout option) and assert only outcomes "
                "supported by the requirement and contract. Use exactly the server URL from the supplied contract; "
                "do not substitute localhost or invent hosts. Include authentication only when required by the "
                "contract and explicitly configured by the caller. Never emit Authorization headers containing "
                "unset variables, empty values, or placeholders such as YOUR_TOKEN_HERE; if a required credential "
                "is unavailable, state that assumption without fabricating a credential."
            )
        if strategy == "cot":
            base += "\nReason carefully internally, but do not reveal private chain-of-thought; return only the requested concise evidence and test artifacts."
        if strategy == "rag" and examples:
            shots = [{"requirement": row["requirement"], "test_example": row.get("reference_test", "")[:3000]} for row in examples]
            base = "Examples (use only as format guidance, not as facts about the current requirement):\n" + json.dumps(shots, ensure_ascii=False) + "\n\n" + base
        return base
    raise ValueError(f"Unknown strategy {strategy!r}")
