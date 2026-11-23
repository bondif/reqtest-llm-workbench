import json

from reqtest.retrieval import retrieve_source
from reqtest.restestbench import ReqTestTool


def test_retrieval_selects_route_and_excludes_tests(tmp_path):
    root = tmp_path / "app"
    root.mkdir()
    (root / "routes.py").write_text(
        '@app.route("/get")\ndef get_data():\n    return {"args": request.args}\n\n'
        '@app.route("/delete")\ndef delete_data():\n    return {}\n', encoding="utf-8")
    tests = root / "tests"
    tests.mkdir()
    (tests / "test_routes.py").write_text('def test_secret():\n    assert True\n', encoding="utf-8")
    spans = retrieve_source("GET /get returns arguments", root)
    assert spans and '/get' in spans[0]["source"]
    assert all("test_secret" not in span["source"] for span in spans)


def test_source_rag_prompt_and_audit(tmp_path, monkeypatch):
    root = tmp_path / "app"
    root.mkdir()
    (root / "routes.py").write_text('@app.route("/get")\ndef get_data():\n    return {}\n', encoding="utf-8")
    spec = tmp_path / "spec.json"
    spec.write_text("{}", encoding="utf-8")
    monkeypatch.setenv("REQTEST_STRATEGY", "source_rag")
    monkeypatch.setenv("REQTEST_SOURCE_ROOT", str(root))
    tool = ReqTestTool()

    class Client:
        spent_usd = 0.0
        def generate(self, prompt, **kwargs):
            self.prompt = prompt
            return 'def test_get():\n    assert True\n', {}

    tool.client = Client()
    target = tmp_path / "test_generated.py"
    tool.generate_test("GET /get returns data", str(target), str(tmp_path), str(spec), "")
    assert "Retrieved application source" in tool.client.prompt
    assert '/get' in tool.client.prompt
    audit = json.loads(target.with_suffix(".source-context.json").read_text(encoding="utf-8"))
    assert audit["retrieved_spans"][0]["path"] == "routes.py"
    assert audit["prompt_sha256"]
