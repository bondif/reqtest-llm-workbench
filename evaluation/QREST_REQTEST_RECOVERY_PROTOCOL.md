# ReqTest vs. Q-REST-at recovery under an injected inference interruption

Status: frozen before running the fault-injection harness. Date: 2026-10-12.

## Question and scope

Under an identical transient inference failure, does ReqTest preserve completed outputs and resume only missing work, compared with the pinned Q-REST-at execution path? This is a software-reliability comparison against one open-source trace-link implementation. It is not a test-quality comparison, an empirical evaluation of Groq, or evidence that ReqTest is unique across all tools.

## Pinned comparator and source observations

Use Q-REST-at/Q-REST-at at commit `44bfd2526c1d2affac0afb9fe41b52ebcf94583d`. Its `src/core/rest.py::RESTSpecification.to_gpt` issues a request per requirement, aggregates responses in local dictionaries, and returns the full `GPTResponse` only after the loop; it does not catch a transport exception or persist a row checkpoint. `src/send_data_gpt.py::main` writes the JSON payload only after `to_gpt` returns. It logs aggregate prompt/completion token counts. Cost calculation, a monetary budget guard, and resume handling are not documented in this path. These statements are limited to the inspected functions and pinned revision.

## Design

Run a deterministic OpenAI-compatible local stub; no external LLM or paid API is called. The stub returns a valid completion for each successful request and injects a single HTTP 503 on the third request in the first attempt. After that interruption, run each path's recovery behavior.

- Q-REST-at: exercise its pinned `RESTSpecification.to_gpt` loop over four requirements. Mimic the pinned caller's write-after-return behavior. A failed first attempt leaves no result payload; restart the whole four-requirement batch.
- ReqTest: invoke the actual `reqtest benchmark` command on a frozen 20-row JSONL fixture, with four held-out requirements. Let the third request fail. Confirm the CLI writes an incomplete manifest/partial score with two streamed rows, then invoke its actual `--resume` path with unchanged settings.

The stub uses identical deterministic response content for equivalent requirement IDs. Count total requests, successful completions, persisted outputs at interruption, duplicate successful completions during recovery, final recovered outputs, and whether settings must be presented again. The counted completion is a synthetic unit; do not convert it to dollars or provider latency. Both arms see one transport failure. The Q-REST-at task is run through its actual pinned `RESTSpecification` class, with the caller's output-write behavior reproduced and a mock transport implementation.

## Prespecified expected contrast

ReqTest should recover four unique outputs with no successful completion repeated. Under the described Q-REST-at path, the first two successful responses are not persisted after the third request fails; restarting all four should repeat those two completions. If the actual observed behavior differs, report it without changing the protocol.

## Limitations

This measures only a single interruption location, four cases, one pinned comparator implementation, and mocked transport. It does not test process termination at every filesystem boundary, rate limits, concurrent runs, live provider billing, downstream artifact validity, or all nearest tools. A fault-injection advantage in this narrow workflow supports an operational utility claim only; it cannot establish methodological originality, overall software superiority, or priority.
