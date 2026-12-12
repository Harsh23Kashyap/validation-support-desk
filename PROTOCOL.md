# Prospective protocol: choosing a model when groups have little validation data

Freeze before any numerical fits or outcomes. This study extends the practical validation question in ShakyPrepend Section 4.1; it does not modify or establish the paper's theoretical guarantee.

## Cohort and source

Use all rows of the official UCI Concrete, Energy (heating target), Airfoil and Yacht datasets already acquired in the adjacent Kuleshov project, after verifying original acquisition hashes. These are non-person engineering measurements. Retain feature-identical rows together using SHA256 of seed plus full feature tuple. Seeds 0..7; splits SHA-uniform below .6 training, .6..8 validation, otherwise test. Train and test are fixed per seed. Validation prefix ordered by a separate hash, with 16, 32 and all available rows. Do not choose datasets/seeds after seeing outcomes.

Nine overlapping audit groups: global plus four training-feature-quartile bins for each of the first two columns; equal boundaries use searchsorted right. Empty training bins are omitted with explicit identity/count; group definitions never use validation or test targets. Scale targets by training min/max and clip to [0,1] on all splits; constant training target is a hard stop. Report clipping counts. Hypothesis class is the bounded constant target mean of each retained training group, with global expert LAST as the source initialization requires. This is a finite, relatively weak expert class and not a competitive general regression benchmark.

## Models and candidate set

Run unchanged pinned public Prepend, Group Prepend and ShakyPrepend, thresholds .1, .01, .001, .0001, step sizes 1 and .5, giving 24 candidates per dataset/seed and 768 actual fits total. Max_updates=100 for all, preserving source cap semantics; record reached-cap and final residual violations separately rather than pretending convergence. Reset NumPy's legacy RNG per candidate using a prospective SHA key, save its state/seed. Source imports may be supplied through an authored dependency shim only for unused matplotlib plotting; no scientific source edits. Prefer an actual installed matplotlib import.

Save every selected rule as group/expert indices, expert constants, all training/validation/test feature/target identities, predictions and losses. No retraining after selection; all validation sizes and criteria use the same fit candidates. No source figures or original code are redistributed without a license.

## Four selection criteria

Each criterion minimizes its score over the same fixed candidate order: method Prepend, Group, Shaky; step 1 then .5; threshold .1,.01,.001,.0001. Exact ties choose first. Squared losses are bounded [0,1].

1. Global mean squared validation loss.
2. Raw maximum conditional validation MSE over nonempty groups. Record any empty audit groups; an empty group is not evidence of safety.
3. Candidate extension: maximum over groups of `(n_g * group_MSE + 32 * global_MSE)/(n_g + 32)`; an empty group reduces to global loss. Fixed pseudocount 32, no tuning.
4. Conservative control: maximum over groups `min(1, group_MSE + sqrt(log(2 * 24 * G / .05)/(2*n_g)))`, empty group scored 1. This is a selection control, not a certified postselection risk guarantee for all other pipeline steps.

## Endpoint and analysis

Primary: at validation size 16, paired difference in held-out worst-group MSE, shrink criterion minus raw worst criterion; lower is better. Compute each dataset's mean across eight seeds, average equally over four datasets. Percentile bootstrap 10,000 dataset-cluster resamples using seed 20261212, report four per-dataset deltas and all 32 pairs. Also global MSE, selected identity agreement, empty-group counts, caps, unshrunk worst excess versus best fixed expert per test group; sizes 32/all and comparisons to global/UCB are registered secondary. Do not claim general improvement from a small interval or a favorable example. Keep dataset-cluster uncertainty distinct from 32 independent datasets.

Run collection once, refuse existing execution-start/terminal files. Validate saved prediction reconstruction and all split/source/RNG/selection/aggregate arithmetic before opening aggregate results. An independent validator must not call the primary source helper or fit runner. No optional rerun or parameter changes after outcomes. Preserve failures and incomplete cases explicitly; if any required fit fails, stop the primary conclusion rather than silently dropping it.

## Useful application

Build a validation-budget review desk: actual candidate loss-versus-support plot, group overlap and counts, criterion comparison, fixed saved fit/rule replay, held-out result explicitly revealed as evaluation rather than a tuning input, and provenance-bearing JSON exports. Any user-selected exploration stays a descriptive saved-cohort replay, not a new study or deployment certificate. Use concise opening, source-grounded charts, accessible keyboard controls and bounded opt-in animation. No email sends.
