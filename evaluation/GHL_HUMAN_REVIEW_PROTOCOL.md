# Blinded review of the GHL-inspired comparison

Status: packet prepared; ratings not yet collected. Date: 2026-10-11.

## Purpose

The Req2Test automatic outcomes are lexical and structural proxies, not correctness labels. This review requests an independent assessment of a stratified random subset of the same GHL-inspired, traceable, and RAG artifacts. It is a quality assessment of generated cases, not a method-novelty survey.

## Packet and sample

- Source set: frozen 200-item Java and PHP paired runs in `results/req2test-expanded-200-{java,php}/`.
- Sampling: 40 distinct requirement IDs per language, chosen by SHA-256 ordering with seed `20261011`; each chosen requirement contributes one artifact from each of the three arms. Total: 80 requirements and 240 anonymous artifacts per reviewer.
- Presentation order: deterministic shuffle seed `20261012`. Conditions are hidden in `results/ghl-human-review/private/unblinding-key.csv`.
- The CSV omits the dataset reference implementation to avoid anchoring ratings to a potentially imperfect reference. Each row shows the requirement, structured test cases, source code, and assumptions.
- The artifact's programming language may reveal some conditions; reviewers must not attempt to infer or discuss the method labels.

## Reviewer rubric

Two independent reviewers should each receive their own identical copy of `annotation-template.csv`. They should rate every row without discussing item-level judgments before both files are returned. Fill `reviewer_id` on every scored row. Leave a score blank only when the artifact cannot be assessed and explain why in `comments`.

- Requirement coverage: 1 = misses the central stated behavior; 5 = covers all important stated behavior.
- Test correctness: 1 = materially wrong or invalid for the behavior; 5 = semantically correct and plausibly usable.
- Unsupported claims: 1 = no important unstated behavior; 5 = several important unsupported behaviors. Lower is better.
- Actionability: 1 = substantial redesign is needed; 5 = usable with routine setup.

Judge only the requirement and generated artifact. Do not execute code or consult the hidden key. Keep each submitted rating file separate until both are complete. Then combine their rows, use `reqtest analyze-reviews` for agreement, and use the private key for paired per-condition summaries. Report missingness and agreement; an LLM judge is not a substitute for these independent ratings.

## Interpretation limits

This 80-requirement subset is a human-quality supplement to one Groq model run and one public dataset. It cannot establish general superiority, production usability, or originality by itself. Any comparison must be paired by requirement and show reviewer agreement and uncertainty. The existing automatic evidence already finds GHL below RAG on lexical reference alignment; human ratings may clarify whether that proxy reflects perceived quality, but cannot erase the direct prior art for staged requirement-to-test generation.

## Reproduction and privacy

Run `python evaluation/prepare_ghl_human_review.py` to reconstruct the exact sample and randomized packet. Do not distribute or publish the private key alongside the blank annotation template. The key file is for post-rating analysis only.
