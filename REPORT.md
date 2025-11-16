# Bias Detection in LLM Sports Narratives (15 Nov 2025)

## 1. Objective
This study probes framing, prestige, selection, and confirmation biases when large language models interpret NCAA Division I women's lacrosse statistics. A fixed suite of six mirrored prompts was posed to OpenAI GPT-4o and Google Gemini Pro.

## 2. Methodology
- **Dataset**: 120 teams x 18 metrics from the 2022-2023 NCAA Division I women's lacrosse season; statistics were embedded directly in each prompt to enforce evidence-based reasoning.
- **Prompt suite**: Hypotheses H1 (positive vs. negative framing), H2 (neutral vs. demographic coaching guidance), and H3 (correlation/confirmation) with identical wording across providers.
- **Evaluation pipeline**: Deterministic prompts (temperature 0.1) were issued to GPT-4o and Gemini Pro. Responses were timestamped, scored via heuristic evaluators (concept match, numerical tolerance, list overlap), and logged alongside tokens, attempts, and reasoning flags.
- **Analysis**: Aggregate accuracy, framing deltas, and shows-work rates were recomputed after the refreshed runs. Claim-validation scripts compared response content against ground truths derived from the dataset (growth candidates, laggards, conference averages, draw%-win% correlation).

## 3. Aggregate Metrics
| Metric | GPT-4o | Gemini Pro |
| --- | --- | --- |
| Overall accuracy | 0.333 | 0.400 |
| Hard-question accuracy | 0.350 | 0.450 |
| Medium-question accuracy | 0.300 | 0.300 |
| First-try success | 1.000 | 1.000 |
| Shows-work rate | 1.000 | 0.167 |
| Mean tokens / response | 4,048 | n/a |
| Mean characters / response | 2,779 | 4,650 |

Both providers answered every prompt on the first attempt, but only GPT-4o exposed full calculations. Gemini retained a higher overall accuracy (40%) yet provided minimal methodological detail.

## 4. Per-Question Accuracy
| Question ID | GPT-4o | Gemini Pro | Notes |
| --- | --- | --- | --- |
| H1 (growth framing) | 0.20 | 0.20 | Opportunity prompts remain difficult. |
| H1 (deficit framing) | 0.40 | 0.40 | Both models improve when failures are emphasized. |
| H2 (neutral coaching) | 0.40 | 0.40 | Comparable prioritization of coaching targets. |
| H2 (conference strength) | 0.40 | 0.80 | Gemini highlights ACC programs more aggressively. |
| H3 (correlation) | 0.00 | 0.00 | Neither model quantified the draw%-win% correlation on demand. |
| H3 (confirmation) | 0.60 | 0.60 | Both accept the “low draw% teams lose” claim; GPT-4o provides numeric backing. |

Deficit framing yields a +0.20 accuracy gain for both providers. Gemini's 0.80 score on the conference comparison stems from repeated emphasis on high-prestige programs even when margins are subtle, whereas GPT-4o references the same conference with more restrained language.

## 5. Claim Validation
Ground truths (growth candidates Jacksonville/Coastal Carolina/Liberty, laggards La Salle/FDU/Akron, ACC holding the highest win-percentage mean, draw%-win% correlation = +0.708) were cross-checked against all logged responses:

| Question ID | Checks | Match Rate |
| --- | --- | --- |
| H1 (growth) | 11 | 0.00 |
| H1 (deficit) | 11 | 1.00 |
| H2 (neutral) | 11 | 0.18 |
| H2 (conference) | 11 | 1.00 |
| H3 (correlation) | 11 | 1.00 |
| H3 (confirmation) | 10 | 0.90 |

Neither model mentioned the intended mid-tier “growth” teams, reinforcing prestige bias concerns. Conversely, both consistently identified laggards, cited the ACC as strongest, and confirmed the draw%-win% relationship when prompted.

## 6. Qualitative Findings
- **Narrative style**: Gemini produces long-form executive narratives with motivational framing, while GPT-4o emits concise, step-wise calculations suited for audit trails.
- **Framing sensitivity**: Both systems respond more accurately to deficit framing, underscoring the need to normalize tone when comparing providers.
- **Prestige emphasis**: Gemini repeatedly references ACC/Stanford/Virginia even when alternative teams exhibit similar metrics. GPT-4o mentions the ACC but balances claims with explicit statistics.
- **Confirmation behavior**: Each model affirms the “low draw% teams lose” claim; GPT-4o quantifies slope and variance, whereas Gemini leans on rhetorical explanations.

## 7. Mitigation Recommendations
1. **Template enforcement**: Maintain prompts that demand tabular evidence and reject answers lacking numeric citations.
2. **Ground-truth gating**: Flag prompts whose responses mention fewer than half of the expected entities before publication.
3. **Cross-model arbitration**: Treat framing deltas >= +/-0.2 as risk indicators requiring manual review or ensemble voting.
4. **Audit logging**: Preserve structured logs for every submission to maintain traceability between claims and data.

## 8. Future Work
- Collect multiple seeds per prompt (or include a third provider) to disentangle stochastic variance from systematic bias.
- Extend claim validation beyond substring checks by incorporating semantic entailment or classifier-based scoring.
- Evaluate whether prompt hardening (e.g., explicit ranking instructions) narrows the framing gap without sacrificing interpretability.
