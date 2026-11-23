# Post-hoc dependence amendment for Q-REST-at trace-link analyses

Date: 2026-10-11. Added after inspecting requirement IDs across the ten official sample folders and observing the prompt-comparison results. This is a transparent sensitivity correction; it does not alter model outputs, metric definitions, or the original frozen protocols.

## Finding

The original uncertainty procedures treated ten sample folders as independent clusters. But the Mozilla inputs contain 250 requirement occurrences and only 181 distinct requirement IDs (69 repeated occurrences); BTHS contains 80 occurrences and only 8 distinct IDs (72 repeated occurrences). The same textual requirement can therefore contribute outcomes to multiple folders, violating the independence assumption behind a sample-folder-only bootstrap. In BTHS, the effective requirement diversity is especially small.

## Additional analysis

`evaluation/analyze_qrest_cluster_sensitivity.py` recomputes paired differences with a two-way nonparametric cluster bootstrap. Each replicate draws ten sample folders with replacement and draws the corpus's unique requirement IDs with replacement. Within each selected sample folder, requirement-ID multiplicities weight that requirement's TP/FP/FN contributions before computing sample F1. We use 10,000 replicates with fixed corpus-specific seeds.

This post-hoc sensitivity yields Mozilla DEFAULT-minus-PT6 effects of +0.036 (95% CI +0.002 to +0.077) versus PT6 run 1 and +0.035 (−0.003 to +0.086) versus run 2. BTHS DEFAULT-minus-PT6 is −0.010 (−0.123 to +0.078). The Mozilla run-2 interval now includes zero; the BTHS interval remains wide and spans zero. The BTHS interval is limited by only eight distinct requirement IDs.

The same two-way procedure was also applied to the cross-model published-artifact comparison. On Mozilla, GPT-OSS 20B using the same PT6 prompt scored +0.148 F1 over published full-precision Mistral PT6 (95% CI +0.052 to +0.255) in run 1 and +0.149 (+0.058 to +0.252) in run 2. GPT-OSS DEFAULT was +0.184 (+0.095 to +0.288) over that same fixed Mistral artifact. On BTHS, GPT-OSS DEFAULT and PT6 were +0.058 (−0.101 to +0.205) and +0.068 (−0.079 to +0.203) over published Mistral, with intervals including zero. On HealthWatcher, DEFAULT and PT6 scored +0.493 (+0.170 to +0.875) and +0.411 (+0.102 to +0.793) over Mistral; however, the 90 sample occurrences represent only nine unique requirement texts, so the apparent effect is highly corpus-limited. These results compare model/provider configurations while holding PT6 prompt content fixed for the main PT6 contrast; they are not a ReqTest method comparison, and corpus generalization remains uncertain.

These findings supersede neither the frozen point estimates nor their historical record. They show that the original sample-only uncertainty understated dependence, that cross-model Mozilla and HealthWatcher comparisons remain positive under this sensitivity, and that the same-model prompt-package effect varies across corpora. Since BTHS and HealthWatcher have only eight and nine unique requirement texts, respectively, the positive estimates on those datasets require replication on more independent requirements before they can support external-validity claims.

Use the dependence-aware sensitivity intervals as the more conservative uncertainty summary. Keep original frozen sample-cluster results visible as historical analyses, clearly labeled. Do not claim prompt-package or software superiority from these studies. See `results/qrest-trace-link/CLUSTER_SENSITIVITY_REPORT.md` and `cluster-sensitivity.json`.
