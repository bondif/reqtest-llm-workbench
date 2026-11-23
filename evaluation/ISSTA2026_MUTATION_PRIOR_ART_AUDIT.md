# ISSTA 2026 mutation-based test-generation prior-art audit

Audit date: 2026-10-11. Discovery method: targeted web search plus inspection of the conference program and public replication-package README. This is a focused audit, not an exhaustive search or a full source-level implementation comparison.

## LLMutantKiller

The ISSTA 2026 paper [“LLMutantKiller: Using Large Language Models to Generate Tests That Kill Mutants”](https://doi.org/10.1145/3832098) has a public [implementation and replication package](https://github.com/neu-se/LLMutantKiller___Artifact). The conference artifact README describes a JavaScript/TypeScript workflow that takes a surviving mutant and its original/mutated code fragments, generates a Jest test, executes it against both versions, and supplies targeted feedback when the candidate is invalid or fails to kill the mutant. It includes a CLI, prompts, mutation metadata, stored outputs, and Docker packaging.

This is direct prior art for LLM-generated tests evaluated against mutants, plus iterative execution feedback and a reusable software artifact. It overlaps ReqTest's mutation-oriented evaluation and its opt-in test-repair feature, so neither mutation evaluation, generate/execute feedback, nor a packaged LLM test workflow can be claimed as unique. Important task differences remain: LLMutantKiller is mutant-directed for JavaScript/TypeScript projects, while ReqTest takes natural-language requirements and evaluates functional behavior over a REST service's requirement-specific mutants. The inspected artifact does not establish requirement-conditioned generation, REST/OpenAPI inputs, or a matched public requirement benchmark. This difference narrows the comparison; it does not establish ReqTest's originality or superiority.

## Mutation score as an outcome

The ISSTA 2026 distinguished-paper replicability study [“Do Coverage and Mutation Scores of LLM-Generated Test Suites Correlate With Their Effectiveness?”](https://conf.researchr.org/details/issta-2026/issta-2026-research-papers/2/Do-Coverage-and-Mutation-Scores-of-LLM-Generated-Test-Suites-Correlate-With-Their-Eff) studies 8,268 suites across 318 Defects4J focal methods and provides a public [replication package](https://zenodo.org/records/21437945). Its abstract reports that coverage and mutation can provide meaningful comparative signals when code supplied to the LLM is reasonably assumed bug-free, but are unreliable in the scenario where supplied code may already contain bugs and the aim is to expose them. This context dependence reinforces that ReqTest's mutant-kill outcome should be reported as benchmark-specific executable discrimination, not treated as a validated proxy for real-defect detection or overall test correctness. ReqTest's services are treated as reference implementations; that makes its setup closer to the regression-style condition, but does not establish correspondence to real defect detection.

## Claim consequences

1. Mutation-based evaluation and feedback-directed test generation are established, with public software artifacts.
2. The remaining task distinction is requirement-conditioned REST behavior testing. RAITG, RESTestBench, Req2REST-Guard, APITestGenie, and the 2026 Vilnius study already overlap that distinction directly; no uniqueness follows from it.
3. ReqTest's current executable outcome is not superior to the published RAITG source-grounded artifacts in the matched four-service comparison or either Task Manager generation replicate. A publishable software claim would need narrowly documented integration utility, independent reproduction/use, and broader direct artifact comparisons; superiority is not supported by present results.

This audit checked repository and conference-program descriptions, not the full LLMutantKiller paper, stored result tables, or live artifact execution. The public artifact itself provides an implementation/comparison target for future source-level review, subject to its runtime and API requirements.
