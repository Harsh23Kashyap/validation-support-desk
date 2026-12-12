# Reading notes — Daniel Hsu / ShakyPrepend

The 29-page v1 paper studies simultaneous conditional loss against a finite expert class over overlapping groups. Algorithm 2 adds Laplace noise to a first-crossing enumerated update; the threshold noise uses sigma and query noise 2 sigma. Algorithm 4 changes the stopping test to the actual fractional update's loss reduction. These stability results do not make an arbitrary practical implementation an end-to-end private estimator, especially when experts themselves are trained nonprivately.

Section 4.1 warns that worst-group hyperparameter tuning becomes noisy with limited validation data. This motivates a prospective extension to selection rather than a claim to improve the theoretical algorithm: compare an explicit support-shrunk validation criterion with raw worst-group tuning on real, non-person engineering datasets.

The pinned public implementation differs from the pseudocode: `shaky_prepend` chooses a random positive pair, subtracts query noise of scale sigma rather than adding scale 2 sigma, and stops under `len(f)*2 < max_updates`. Since the list stores two entries per rule, the cap is not a count of updates. Fractional evaluation uses the requested step size, but the stopping test compares full expert losses. We will preserve these source bodies and label the practical learner as released-code behavior. This is not a theoretical refutation or replication of the paper's exact figures.

The full extracted text and relevant source paths were read. All ten figures were subsequently inspected visually on pages 10–14 and 17–19; no experiment or protocol was changed. Source repository has no standalone license; original source and figure bytes remain local, acquired from the pinned URL.

Current faculty role was checked against the Columbia personal and official pages. FAQ states no internship/RA openings and no external research visitors without a prior relationship. No internship solicitation or mail is authorized; record this constraint in any later draft.
