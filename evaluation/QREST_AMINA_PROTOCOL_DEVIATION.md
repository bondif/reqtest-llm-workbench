# AMINA protocol deviation record

Date recorded: 2026-10-12. Frozen protocol: [`QREST_AMINA_EVIDENCE_GATE_PROTOCOL.md`](QREST_AMINA_EVIDENCE_GATE_PROTOCOL.md).

The evidence-output arm was run and scored before the planned same-model PT6 replication arm. The two arms were both specified before the AMINA corpus was downloaded, and the PT6 prompt and evaluation cases were not changed after seeing the evidence-arm results. However, the execution order deviated from the frozen arm order, and the PT6 results were not yet observed when this record was written. The post-hoc timing weakens the independence of the baseline comparison and must be disclosed.

The published PT6 arm also uses the upstream 512-token completion cap; the evidence-output arm was implemented with a 2,048-token cap to accommodate span objects. Thus completion cap and response format differ in addition to prompt instructions. Treat all between-arm contrasts as exploratory pipeline comparisons; none isolates the effect of the deterministic gate.
