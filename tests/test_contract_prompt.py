from reqtest.prompts import build_prompt


def test_contract_prompt_constrains_api_test_design():
    prompt = build_prompt(
        "Create a unique pet then retrieve it using OpenAPI paths /pet and /pet/{petId}.",
        "pet-1", language="typescript", strategy="contract",
    )
    assert "use only documented operations" in prompt
    assert "create-then-read" in prompt
    assert "set that identifier explicitly in the create payload" in prompt
    assert "bounded timeout" in prompt
    assert "AbortSignal.timeout" in prompt
    assert "avoid tests for unrelated endpoints" in prompt
    assert "do not substitute localhost" in prompt
    assert "unset variables, empty values, or placeholders" in prompt
