# Scoring decisions and new experiments

The [offline analysis](analysis.json) retains every suite ID, score, function count and paired contrast. The original 384 suites, their two listed mutants per intent and their planned primary score remain unchanged. The [protocol](../../evaluation/prospective/extension.md) sets out the design assumptions for the two later experiments. The generated tests are untrusted code. Inspect them before running them and use the offline containers. Keep credentials outside the container.

## Decisions on the same artifacts

The original cohort loses one suite at compilation and 138 at reference execution. Static function and assertion filters, strict counts after exit zero and runtime assertion checks each remove zero additional suites. Of 490 executed mutant pairs, 477 exit unsuccessfully. Four fail in setup and 473 have attributable assertion failures in calls. The planned denominator remains 768. In matched replay the trace filter retains all 457 passing nodes. The two scores answer different questions about accepting the entire submission and retaining evidence from passing tests within it.

| Prompt | AST test definitions | Multiple definitions | Strict hits | Matched hits | Change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published | 95 | 0 | 124 | 124 | 0 |
| Basic | 260 | 68 | 121 | 139 | 18 |
| Traceable | 163 | 37 | 116 | 120 | 4 |
| Contract | 156 | 30 | 112 | 121 | 9 |

Each arm contains 96 planned suites and 192 pairs. Counts of functions use parseable Python and names beginning with `test_`. The syntax error was in the published arm. Strict gates accepted 171 of 248 single function suites and 74 of 135 larger suites. All 31 additional detections arise in the latter group. Prompt, behavior and size vary together. The number of functions was not randomly assigned.

The paired published minus basic difference moves from +1.56 points to −7.81 points. Its paired change is −9.38 points with a descriptive 95% interval from −16.67 to −3.13. The analysis uses 10,000 draws of whole intents within the fixed services, keeping both scoring rules together. Interval endpoints are the 250th and 9,750th sorted draws. All six paired comparisons are retained in `original.contrasts`.

## Fixture information

FastAPI contributes 82 of the original 85 additional precise wording passes. The [96 call factorial](factorial/plan.json) changes just one line for the valid ID within each wording. On 48 listed pairs per cell, low detail scores 3 without and 38 with the ID. High detail scores 6 without and 43 with it. The marginal fixture difference is +75.00 points, the detail difference is +8.33 and the interaction is +4.17. The strict rule also excludes two skipped suites with exit zero. This is a four intent FastAPI experiment, distinct from the earlier probe that listed three possible IDs.

## Stateful services

The [32 requirements and calibration tests](business/business.json) describe two authored services with synthetic identities and isolated in-memory state. Each requirement has one seeded fault. The [64 call schedule](business/plan.json) pairs the basic and published instructions with Qwen 3.8 27B. Both use the same schema and specified initial state. All 32 calibration tests pass and detect their assigned fault. No generated suite is repaired.

| Service | Published strict / matched | Basic strict / matched |
| --- | ---: | ---: |
| Warehouse | 8 / 8 | 9 / 14 |
| Library | 8 / 8 | 0 / 11 |
| Total out of 32 | 16 / 16 | 9 / 25 |

The raw matched replay records 247 passing nodes. The runtime trace excludes one node in L05 and leaves all 41 detections unchanged. L01 basic expects 200 for a loan before checkout and receives 404. Two other tests correctly detect the clock authorization fault. L13 published checks that renewal changes the due date but accepts the wrong increment. These are distinct examples of a failed suite retaining useful evidence and a passing suite missing a fault. Tests retain their original order and can share state.

## Message specificity

The [additional T4 variant](message-probe/calibration.json) returns a generic error message and places the missing identifier in an unrelated request field. Of 48 outputs, 39 originally detected both faults and passed again. Only 11 detect the new variant. Compare [the broad predicate](message-probe/T4-precise-contract-20b-1.json) with [the field predicate](message-probe/T4-precise-published_prompt-20b-2.json). The probe was chosen after inspecting outputs. It is outside the original metric and does not estimate semantic accuracy.

## RAITG evidence

The [audit](raitg.json) records 688 fresh generation rows, source hash verification and 80 comparisons of published Task Manager inputs. Both runs used commit aede3cd. The task subset in combined.json and the standalone file contain identical records after JSON parsing. Both manifests agree on the 54 mutant identifiers and the digest of app/main.py. The older manifest also verifies the frozen mutant file. The audit checks the SHA256 of each published seed 1 input, the earlier extracted text and later reconstructed text after normalizing line endings. Every retained later file matches its reconstruction. Rejected later files were deleted by the historical scorer, so their transformed texts are reconstructed only.

| Archived outcome | GPT-OSS 20B | GPT-OSS 120B |
| --- | ---: | ---: |
| Individual collection or interruption, exit 2 | 212 | 263 |
| No tests collected, exit 5 rejected | 47 | 77 |
| Test failures, exit 1 | 0 | 3 |
| No generated source | 5 | 0 |
| Individual acceptance | 0 | 1 |
| Earlier grouped collection errors | 37 | 0 |
| Earlier grouped exclusions before collection | 39 | 0 |
| Earlier grouped files without named errors | 4 | 0 |

The earlier Task Manager scorer used grouped collection and excluded empty or excessive sleep estimates. A group exit of 2 leaves the unflagged files without proof of passing. The later scorer removed fences and top level calls and checked individual files. The harness digests differ. The earlier recorded FastAPI and SQLAlchemy versions were 0.143.0 and 2.1.4. The later environment specification pins 0.138.2 and 2.0.51. Identical runtime environments cannot be assumed.

For the published source arm, preprocessing changes 16 of 40 inputs. Five files lose gate credit and six gain it. Named mutant sets change for 26 requirements. R-TASK-035 has a SQLAlchemy collection error in the grouped log and gains named detections in the later run. For the published requirement arm, 11 lose and three gain gate credit. Named mutant sets change for 17 requirements. Individual IDs and mutant set differences are under `published.pairs`.

The fresh pipeline joined executable fields from extracted JSON. Verifier violations led to one repair attempt on 344 of 344 earlier and 342 of 344 later calls. The later policy accepted 335 repairs when the verifier passed or its violation count did not increase. The earlier Task Manager limit was 2,500 completion tokens versus 8,000 in the later run. In each replication 333 of 344 raw files contained zero AST function definitions starting with test, including empty outputs. Module statements can execute during collection. Neither a successful parse nor a repair proves runnable pytest behavior. Multiple factors differ, so the archived comparisons remain supplementary. See [20B](../raitg-four-service-comparison/REPORT.md) and [120B](../raitg-four-service-120b/REPORT.md) for the historical scores. This audit supersedes descriptions assuming identical single file validation across every arm.

## Reproduce

From the repository root with Python 3.13, rebuild the numerical analysis without new calls, check the archive and generate the paper tables. The RAITG command also needs a trusted checkout of the pinned upstream source because it uses its extraction functions.

~~~bash
python evaluation/prospective/extension_analysis.py --out results/extensions/analysis.json
python evaluation/audit_raitg_artifacts.py --upstream data/cache/TestCaseGen_Research --out results/extensions/raitg.json
python evaluation/prospective/verify_artifacts.py --out results/extensions --check
python evaluation/rebuild_paper_artifacts.py --out results/paper-artifacts
~~~

Build the [locked image](../../evaluation/prospective/README.md) before execution. Replay into fresh directories. The business runner expects a generations directory under its output root. Copy only the archived generation records there. The following shell commands use a POSIX shell.

~~~bash
P=evaluation/prospective
X=results/extensions
R=results/new-replay
python $P/execute_docker.py --generations $X/factorial/generations --out $R/factorial/executions --workers 5
python $P/message_probe.py --out $R/message-probe
python $P/business_runner.py calibrate --out $R/business
cp -R $X/business/generations $R/business/
python $P/business_runner.py executions --out $R/business
python $P/business_runner.py replay --out $R/business
~~~

The archived manifests cover original bytes. Replays may vary in timing, paths or outcomes. To intentionally make new Groq calls, set GROQ_API_KEY, keep the shared budget directory across both studies and use a fresh root. The factorial uses the original pinned FastAPI calibration.

~~~bash
python evaluation/prospective/extension.py factorial --root results/new-study --freeze
python evaluation/prospective/extension.py factorial --root results/new-study
python evaluation/prospective/business_runner.py calibrate --out results/new-study/business
python evaluation/prospective/extension.py business --root results/new-study --freeze
python evaluation/prospective/extension.py business --root results/new-study
~~~

Run the same execution commands with the new study paths. New model calls form a separate experiment. Never replace the published records with regenerated responses.
