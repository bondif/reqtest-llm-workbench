# Evidence levels and selected failures

This report is a descriptive reanalysis of saved outputs. The machine readable matrix is [`evidence-matrix.json`](evidence-matrix.json). Rebuild it without model inference by running `python evaluation/build_evidence_matrix.py` from the repository root. Run with `--check` to verify the saved matrix against twelve hashed input files.

## What the outcomes measure

The Req2Test offline metrics describe output structure, identifier agreement, and lexical reference overlap. They are not behavior checks. RESTestBench and RAITG execute generated tests on an unchanged service and then score mutant detection. Their fault scores have different mutant denominators, so percentages must remain within their own study. None of the released artifacts applies all three levels to one common corpus.

For the 40 requirement FastAPI comparison, ReqTest traceable passed the reference gate in 37 cases and had a 90.0% requirement weighted fault score. The adapted prior prompt passed in 33, 37, and 35 cases across three independent runs, with scores of 80.0%, 90.0%, and 85.0%. The mean fault fraction among reference gate passes was 97.3% for ReqTest and 97.0%, 97.3%, and 97.1% for the three prompt runs. Thus the observed variation mainly enters through reference gate success in this sample. The three run exploratory interval for ReqTest minus adapted prompt spans −4.2 to +15.0 percentage points. The adapted prompt is not the complete APITestGenie system.

In three separate RESTestBench service studies, the contract condition had lower reference pass and fault detection counts than traceable on FastAPI and NestJS, but slightly higher counts on TodoApp. Their protocols and samples differ, so the service outcomes are not pooled into a confirmatory effect. In the four service RAITG study, ReqTest scored 1.48% versus 0.02% for a newly generated same model source grounded prompt, but 3.91% for RAITG's published source grounded artifacts. Those published artifacts used a different model. The latter comparison does not isolate the generation method.

## Purposively selected case checks

These cases were selected after seeing the results to explain distinct failure mechanisms. They do not estimate how often each mechanism occurs across projects.

| Case | Saved evidence | Interpretation |
| --- | --- | --- |
| FastAPI requirement 8, adapted prompt | The [run v4 audit](apitestgenie-prompt-fastapi-40-host-v4/fastapi/generated_tests/req_8/test.prompt-audit.json) records `code_extracted: false` and the saved test file contains no executable source. Run v6 also failed the reference gate for this requirement; run v5 passed. | One prompt generation can fail before test execution, and the same fixed input can yield a different outcome in another generation. |
| FastAPI requirement 11, contract condition | The [generated source](restestbench-fastapi-unscored-40/reqtest_contract20/fastapi/generated_tests/req_11/test_api.py) marks its only test with `pytest.mark.skip`. The [summary](restestbench-fastapi-unscored-40-summary.json) records a passing reference gate but zero of two mutants killed. The traceable condition passes and kills both mutants. | The benchmark's pass gate can count a skipped suite as valid. A stricter interpretation reduces contract's executable pass count in this FastAPI study from 34 to 33 of 40; its fault score remains unchanged because the skipped suite killed no mutants. |
| FastAPI requirement 16, traceable condition | The [generated source](restestbench-fastapi-unscored-40/reqtest_traceable20/fastapi/generated_tests/req_16/test_api.py) asserts HTTP 404. It passes the reference service and kills one of two mutants; the golden test kills both. The [benchmark requirement](https://github.com/casablancahotelsoftware/RESTestBench/blob/4decc1e36ea3dd41b64ce3e3ac6a85bc72df36ae/data/requirements/fastapi/requirement_16.json) specifies 404 for an unknown user. The second mutant changes the error detail while retaining 404. | The written requirement does not quote a required detail value. Whether failure to kill that mutant means a weak oracle is open to interpretation and needs independent adjudication. |

The case checks make two boundaries visible. A passing reference gate is not always evidence that a test ran, and a mutant kill is only a valid measure of requirement coverage when the mutant clearly violates the stated requirement. Neither an automated structural score nor a second LLM judge resolves these boundaries on its own.
