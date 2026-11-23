# APITestGenie source and artifact audit

Audit date: 2026-10-12. This is a bounded source review of the public replication package, not a reproduction of the full industrial system described in the paper.

## Pinned sources

- Paper: Pereira, Lima, and Faria, “APITestGenie: Generating Web API Tests from Requirements and API Specifications with LLMs,” AST 2026, [DOI 10.1145/3793654.3793743](https://doi.org/10.1145/3793654.3793743), [arXiv](https://arxiv.org/abs/2604.02039).
- Public replication repository: [Andrepereira2001/ApiTestGenie](https://github.com/Andrepereira2001/ApiTestGenie), inspected at commit `9204e88ed3378a441b656b56686bd8c4c003889c` (commit date 2025-10-13).
- The pinned public package is GPL-3.0 and was cloned into ignored `data/cache/apitestgenie-audit` for read-only inspection. No source was copied into the ReqTest package.
- Re-run the source/hash verification with `python evaluation/audit_apitestgenie_source.py` after checking out the exact revision at the documented cache path. Machine-readable findings are saved in [`results/apitestgenie-source-audit.json`](../results/apitestgenie-source-audit.json).

## What is present in the pinned replication package

- Two hard-coded example services and associated user stories: PetShop and CatFact. `main.py` fetches each API description from a live URL at run time, so the package does not freeze those API documents.
- Generation uses `ChatOpenAI(model="gpt-4o")` through LangChain and reads `OPENAI_API_KEY`. The package's public `main.py` does not configure an alternate provider/base URL; no Groq-compatible configuration is exposed in this path.
- The prompt embeds the requirement and API specification and requests a formatted narrative plus TypeScript/Jest code. The `generate.py` source has no retrieval/vector-store component, despite the paper's full approach describing RAG for large specifications. The replication package therefore should not be treated as a full implementation of every paper component.
- The generated text is split using marker positions (`REQUIREMENT:`, `ENDPOINTS:`, `TEST:`) and written to `test_output/generation.txt` and `test_output/test.ts`; the prompt is also written to `test_output/prompt.txt`. Writes overwrite those paths. The inspected public runner handles one selected example per invocation; no batch checkpoint/resume or per-request cost reservation appears in this path.
- A separate Node/Jest container runs the generated `test_output` suite. The package uses Docker Compose and has both Python and Node dependencies. The empty `src/execute.py` is not the executed test runner; the Dockerfile's Node stage runs `npm test`.
- The paper reports a larger evaluation on 10 APIs (including industrial APIs), 25 unique requirements, 75 total generation attempts, 69.3% of attempts judged syntactically and semantically valid, and at least one valid test for 88.6% of requirements within three attempts. It describes a workshop with 15 practitioners (11 responses). These industrial cases are not supplied in the inspected replication package, which exposes only two public examples.

## Comparison with ReqTest

| Dimension | APITestGenie paper / pinned public package | ReqTest evidence |
|---|---|---|
| Task | Direct overlap: requirement + OpenAPI to executable API tests | Direct overlap: natural-language requirement, optional API contract, executable test artifacts |
| Public replication scope | Two examples, live-fetched specifications, GPT-4o/OpenAI path, Docker + Jest | Python CLI; public datasets and API mutation benchmarks; OpenAI-compatible endpoint, tested Groq path |
| Evaluation oracle | Paper combines syntax/execution and manual semantic review; public package runs Jest | Multiple public execution/mutation settings; test outcomes remain mixed and golden/published artifacts can outperform ReqTest |
| Checkpointing and spend | Paper reports generation cost; pinned example package overwrites files and has no inspected pre-request cumulative cap or batch resume | Durable pre-request reservation and project-wide $20 cap; content/config/source-validated resume in benchmark CLI |
| Superiority evidence | Paper's industrial study is larger and includes practitioner feedback, but its industrial artifacts are not in the public replication package | Existing two-example matched check is small and mixed; it cannot establish superiority over the paper or system |

These differences support a scoped claim that ReqTest is a reusable evaluation/reproducibility harness with explicit spend and resume controls. They do not show that ReqTest generates better tests, that the combined workflow is unique, or that APITestGenie's full industrial system lacks equivalent capabilities. The software-level advantage needs independent external use or a matched task-based reproducibility comparison before being claimed as superiority.

## Source hashes

SHA-256 at the pinned checkout:

| File | SHA-256 |
|---|---|
| `README.md` | `b48f407b14a7661aafc6c518de7b436a611fc31c0db06467f2a4abaf0df40dad` |
| `src/main.py` | `b26fa177889665d21079f3ed126c74424d6be066dace717d0a9cc3bc700a8036` |
| `src/generate.py` | `2421c05f0c4d847a254eb1685db2e563cc65af43985142b01bf0dfefa54c8af5` |
| `src/utils.py` | `2fbf61c32f7a71fb1d15dc8ed8148c5ab411fc2bfea824a90fb2bb6f2623af84` |
| `src/execute.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `Dockerfile` | `37ec08f903d116a204caac04ec560c7fa3240126482a7e16e869d8e81eb216cb` |
| `compose.yaml` | `4807ea4d08adbacd4accfc1f9d80909848bbdce037bb9e8eb2d19d7d3dc0a7c6` |
| `package.json` | `33db0a8f4c0b7f9b362095b42d31eb8c9a2332db4b16825ed2ec9bc354e114a2` |
| `requirements.txt` | `36d8cdd772f5007267a05a68d000870453aa66ca9011b1f129946aece3a6ec69` |

The paper-level results above come from the paper itself; source claims above come only from the pinned public package. This distinction is essential because the public artifact does not contain the industrial evaluation data or every described system component.
