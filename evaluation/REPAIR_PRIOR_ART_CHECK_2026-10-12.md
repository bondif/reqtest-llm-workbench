# Targeted prior-work check: runtime test repair

Checked 2026-10-12. This is a focused source check, not a systematic review or proof of uniqueness.

| Work | Verified overlap | Relevance to ReqTest |
|---|---|---|
| [TestART](https://arxiv.org/abs/2408.03095) | Its authors describe automated generation and repair iteration, template-based repair of LLM-generated tests, and coverage feedback. | A generation-repair loop is established prior work. ReqTest's one-call, mutant-blind repair and assertion-expression gate are narrower implementation choices; their uniqueness is unverified. |
| [TaRGET / TaRBench](https://arxiv.org/abs/2401.06765) | Its authors report automated test-case repair using a fine-tuned language model and a public benchmark of broken tests. | Automated test repair and empirical repair evaluation are established. TaRGET's fine-tuning differs from ReqTest's inference-only constraint, but that difference alone does not establish a new method. |

ReqTest's post-hoc Qwen repair raised validity from 21/92 to 26/92 and equal-service effective mutation score from 0.00642 to 0.00812 on two previously inspected RAITG services. Both published RAITG references remained stronger. The AST safeguard retains original assertion expressions, but it does not prove semantic preservation of setup. The current evidence supports a bounded software feature and exploratory improvement over ReqTest's own earlier output; it does not justify an originality or field-wide superiority claim.
