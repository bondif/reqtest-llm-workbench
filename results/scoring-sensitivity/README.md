# What changes under matched scoring?

The [joint analysis](summary.json) uses the archived generations and preserves the original strict scores. Each gap is published minus basic in percentage points. Entries for the two prompts are strict / matched detections out of the same number of planned suite and mutant pairs.

| Service | Pairs per prompt | Published | Basic | Strict gap | Matched gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| FastAPI | 96 | 45 / 45 | 52 / 60 | −7.29 | −15.63 |
| Flask-RESTX | 96 | 79 / 79 | 69 / 79 | +10.42 | 0.00 |
| Warehouse | 16 | 8 / 8 | 9 / 14 | −6.25 | −37.50 |
| Library | 16 | 8 / 8 | 0 / 11 | +50.00 | −18.75 |

The gap moved toward basic on every service. Only the library changed winners. Pool within each experiment separately. The original gap changed by −9.38 points and the Qwen gap changed by −50.00. The changes are exploratory. The eight original strict contrasts form the separate Holm family.

## Paired resampling

For each experiment, initialize Python Random with 34673. Sort services and intents by their archived IDs. For each of 10,000 draws, sample as many intents with replacement from each service as it originally contributed. Retain both prompts and both rules for every sampled intent. Each experiment is balanced, so integer differences in detection counts determine the signs exactly. The summary keys encode strict then matched signs, with zero denoting a tie. A positive strict and negative matched gap occurred in 5,254 original draws and 9,571 Qwen draws. These are sensitivities to the observed intents in fixed services. They give no probability for an unseen project. Omitting either F4 or T2 alone puts basic ahead under both rules when the two services retain equal weights.

## Attribution and state

The strict plugin searches for AssertionError in the failure report during a call. The runner also uses the terminal classifier for failed tests. Matched replay inspects the exception type for the same pytest identity. The exact sets of credited suite and mutant pairs agree on all strict passes in each experiment. Matched replay adds 31 and 16 pairs, respectively, from rejected suites.

We selected every node credited for an additional pair. Each node ran by its exact pytest ID with the original file and fixtures on a fresh reference service, then on a fresh instance of each originally detected variant if it qualified. A pair survives if any of its original detecting nodes qualifies and fails by assertion on that variant. This checks additional detections only. It preserves module initialization and declared fixtures, while removing preceding tests.

| Experiment | Qualifying nodes in isolation | Extra pairs reproduced |
| --- | ---: | ---: |
| Original | 22 / 25 | 28 / 31 |
| Qwen | 21 / 25 | 15 / 16 |

All three original losses involve T2. In L06 earlier checkouts created Amy's loans. Without them, Sam's two return tests encountered 404 instead of 403. See [atlas](isolated/044.json) and [dune](isolated/043.json). The four credited L06 nodes all lost eligibility, removing one pair. In L05 the GET test leaves the response unchecked. The [renewal](isolated/028.json) and [return](isolated/029.json) assertions still detect a mutation in the shared lookup function. They do not directly establish GET coverage.

Among the 39 T4 suites detecting both original faults, 5 of 22 precise and 6 of 17 less explicit suites detected the additional message variant. Only the precise wording locates the identifier in the JSON error message. This targeted probe measures sensitivity to one implementation change.

## Reproduction

From the repository root, run the offline summary and manifest checks. The summary validates suite identities, source hashes, credits and node records. No inference is needed.

~~~bash
python evaluation/prospective/scoring_sensitivity.py --out results/scoring-sensitivity/summary.json
python evaluation/prospective/verify_artifacts.py --out results/scoring-sensitivity --check
python evaluation/rebuild_paper_artifacts.py --out results/paper-artifacts
~~~

Optional execution uses the [locked Docker image](../../evaluation/prospective/README.md) and a fresh directory. Inspect untrusted test sources before replay. The containers run without external networking or inference keys. The original image ID is sha256:b4ef3b78478a3ea65721b2f53b953f996fdfeef9d0b3bd064912c5d8faf7c116.

~~~bash
python evaluation/prospective/isolated_nodes.py --out results/new-isolated
python evaluation/prospective/scoring_sensitivity.py --isolated results/new-isolated --out results/new-summary.json
~~~

Compare numerical summaries. Raw logs contain elapsed times that may differ between runs.
