import json

import pytest

from reqtest.alloy import ALLOY_OUTPUT_SCHEMA, build_alloy_prompt, generate_alloy_tests, validate_alloy_response, normalize_alloy_command


def payload(requirement_id="model/pred", evidence="Every user follows no one"):
    cases = []
    for index in range(3):
        cases.append({"id": f"positive-{index+1}", "expect": 1,
                      "alloy_command": f"run Positive{index+1} {{ some User }} for 1 User expect 1",
                      "evidence": evidence})
    for index in range(3):
        cases.append({"id": f"negative-{index+1}", "expect": 0,
                      "alloy_command": f"run Negative{index+1} {{ no User }} for 1 User expect 0",
                      "evidence": evidence})
    return {"requirement_id": requirement_id, "instances": cases}


def test_alloy_prompt_contains_model_requirement_and_traceability_context():
    prompt = build_alloy_prompt("Users cannot follow themselves", "m/inv1", "sig User {}",
                               previous_requirements=["Every user has a name"], strategy="traceable")
    assert "sig User {}" in prompt
    assert "m/inv1" in prompt
    assert "Every user has a name" in prompt
    assert "verbatim evidence" in prompt
    assert "chain-of-thought" in prompt


def test_alloy_basic_prompt_explicitly_disables_evidence():
    prompt = build_alloy_prompt("Requirement", "m/r1", "sig A {}", strategy="basic")
    assert "evidence` field to an empty string" in prompt


def test_validate_alloy_response_builds_combined_code():
    result = validate_alloy_response(json.dumps(payload()), "model/pred", "traceable")
    assert result["requirement_id"] == "model/pred"
    assert result["generated_test_code"].count("run ") == 6
    assert result["generated_test_code"].count("expect 1") == 3
    assert result["generated_test_code"].count("expect 0") == 3


@pytest.mark.parametrize("mutation", ["few", "wrong_id", "polarity", "no_evidence", "expect_mismatch", "no_run"])
def test_validate_alloy_response_rejects_invalid_output(mutation):
    value = payload()
    if mutation == "few":
        value["instances"].pop()
    elif mutation == "wrong_id":
        value["requirement_id"] = "different"
    elif mutation == "polarity":
        value["instances"][3]["expect"] = 1
    elif mutation == "no_evidence":
        value["instances"][0]["evidence"] = ""
    elif mutation == "expect_mismatch":
        value["instances"][0]["alloy_command"] = "run Positive1 { some User } for 1 User expect 0"
    elif mutation == "no_run":
        value["instances"][0]["alloy_command"] = "some User"
    with pytest.raises(ValueError):
        validate_alloy_response(json.dumps(value), "model/pred", "traceable")


def test_generate_alloy_tests_uses_local_validation_and_returns_provider_metadata():
    response = json.dumps(payload(evidence="Requirement"))

    class Client:
        json_mode = None
        def generate(self, prompt, **kwargs):
            self.json_mode = kwargs.get("json_mode")
            assert "Alloy model" in prompt
            return response, {"usage": {"prompt_tokens": 9}, "latency_seconds": 0.1}

    client = Client()
    result, metadata = generate_alloy_tests(client, "Requirement", "model/pred", "sig User {}")
    assert client.json_mode is None
    assert metadata["usage"]["prompt_tokens"] == 9
    assert len(result["instances"]) == 6


def test_traceable_validation_requires_evidence_from_current_requirement():
    with pytest.raises(ValueError, match="verbatim substring"):
        validate_alloy_response(json.dumps(payload()), "model/pred", "traceable", "A different current requirement")
    valid = validate_alloy_response(json.dumps(payload()), "model/pred", "traceable",
                                    "Every user follows no one in the system")
    assert len(valid["instances"]) == 6


def test_normalize_double_escaped_alloy_lines_only_when_needed():
    assert normalize_alloy_command("run A {\\n some User } expect 1") == "run A {\n some User } expect 1"
    source = "run A {\n some User } expect 1"
    assert normalize_alloy_command(source) == source
    assert normalize_alloy_command("run A {\n some User \\n} expect 1") == "run A {\n some User \n} expect 1"
