# Selecting a model with little group-level validation data

This extends a practical question in ShakyPrepend Section 4.1. The paper warns that noisy worst-group validation can select poorly with small samples. We tested a fixed shrinkage criterion that pulls each group loss toward the global loss with a pseudocount of 32. We did not change the learner or prove a new guarantee.

The primary comparison used 16 validation rows. Support-shrunk selection minus raw worst-group selection changed held-out worst-group squared loss by **−0.0014574**, averaging equally over four engineering datasets. The registered four-dataset cluster bootstrap interval was **[−0.0035011, +0.0005863]**. It crosses zero. Ten of 32 paired splits improved, 17 tied and five worsened. Yacht's dataset mean was worse. This is not a clear overall improvement.

| Dataset | Mean paired difference |
| --- | ---: |
| Airfoil | −0.0003075 |
| Concrete | −0.0033760 |
| Energy | −0.0036262 |
| Yacht | +0.0014800 |

All **768 actual fits** completed: three released-code learners, two step sizes, four thresholds, four datasets and eight splits. All criteria and validation budgets reused those fixed fits. The candidate set used constant experts estimated on overlapping feature groups, so it is limited and is not a competitive modern regression benchmark. Targets were normalized using training extrema and clipped to [0,1]; clipped rows are retained. Groups are defined by training-feature quartiles rather than protected demographic groups. Feature-identical rows stay in the same split. These conditions limit broader interpretation.

Two fits reached the source's cap. Every candidate remains in the saved cohort; a cap is not treated as convergence. The released source chooses random positive pairs, uses a different noise scale and fractional stopping test from the paper pseudocode, and counts its cap through list length. These differences are explicit, source bodies are unchanged, and this is not a theoretical-algorithm replication or privacy certification.

The independent scalar validator reconstructed all 768 rule sequences and all predictions with maximum discrepancy 0.0. An independent row-wise calculation checked all 384 budget/criterion selections, group losses and the registered cluster bootstrap. The first validator rejected a stdout hash because the collector printed its terminal status after hashing that log. The original manifest and log remain unchanged; the checker now verifies the exact hashed prefix plus the single known terminal-status append. Scientific result bytes were never rewritten or rerun.

The application exposes group support, validation score comparisons, optional held-out evaluation, decision-list replay and provenance-bearing exports. Interaction is a saved-cohort review, not a new validation run or a recommendation for a high-stakes system. The full extracted paper text and all ten figures were read; the coverage ledger is retained locally.
