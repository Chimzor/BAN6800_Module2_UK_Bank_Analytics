# Module 5 Q&A appendix

## Why was a churn model not released?

The modelling extract has no populated churn labels or account-closure dates. The only observed binary target is `high_value_flag`, which is derived from balance and is not a churn outcome.

## What model was selected?

Gradient boosting was selected by cross-validated ROC-AUC. Its held-out ROC-AUC is 0.515 (95% CI 0.471–0.562), with a one-sided permutation-test p-value of 0.256. These results do not establish useful discrimination.

## Why not include balance?

Balance defines the proxy target. Including it produces ROC-AUC 0.9999 through target leakage, not useful prediction.

## What do the explanations show?

SHAP ranks tenure and age highest, but SHAP–LIME rank agreement is poor across the three sample cases. Explanations describe the fitted calculation; they do not prove causality or justify action.

## What did the counterfactual test show?

For the same customer, both increasing tenure from 84 to 150 days and decreasing it to 60 days cross the operating threshold. Because the direction is contradictory, no coherent customer recourse can be offered.

## What is the fairness result?

The regional disparate-impact ratio is 0.25, below the 0.80 review floor. Northern Ireland has only 52 test records and is flagged as underpowered. Region-based post-processing narrows the demographic-parity gap but reduces accuracy from 0.640 to 0.508.

## Does low PSI mean the model is stable?

No. Train-versus-test PSI is 0.019, but the score distribution is flat. Up to 34.2% of decisions flip under audited perturbations because the threshold lies inside the model's noise band.

## What is needed before a future release?

- A signed-off churn definition and twelve-month account-closure outcome.
- Longitudinal product, service and transaction history.
- A time-based holdout representing the intended scoring population.
- Pre-agreed utility, calibration, fairness and privacy release gates.
- Human review, customer recourse and monitoring procedures.

## What controls are active now?

Model status is `withheld`, customer decision use is `prohibited`, and human approval is required. The dashboard presents validation evidence only.
