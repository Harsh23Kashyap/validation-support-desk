# Validation Desk

A source-bound study and practical model-selection desk for small, overlapping validation groups.

[Interactive website](https://harsh23kashyap.github.io/validation-support-desk/) · [Findings](FINDINGS.md) · [Prospective protocol](PROTOCOL.md) · [Attribution](ATTRIBUTION.md)

768 actual fits and all independent rule/prediction checks are saved. The support-shrunk criterion's small mean gain has a cluster interval crossing zero, with a worse Yacht result. No clear overall improvement or differential-privacy guarantee is claimed.

## Reproduce the study

Use Python 3.11 and `pip install -r requirements.txt`. Acquire the unchanged original source at the exact pin in SOURCE_MANIFEST.json into `sources/upstream`. Acquire the four original UCI files at the URLs and hashes in DATA_MANIFEST.json into their named `sources/` folders. We do not redistribute unlicensed upstream source. The runner imports the pinned functions directly, without modifying them.

Run `python study/run.py` only in a fresh results directory; it refuses to replace the first execution. Then run `python study/validate.py`, `python study/analyze.py` and `python study/validate_analysis.py`. The first analysis also refuses overwriting. Results include every fitted candidate and cap status, split, target transformation, group definition and prediction.

`python study/build_site.py` projects validated results into 32 lazy-loaded public files. `python study/check_release.py` checks those projections and original scientific hashes with the standard library. `node study/check_browser.mjs` checks the actual browser rule-path/export functions on every selected held-out case. Serve `website/` over HTTP. CI validates saved data and browser functions; it does not rerun model fitting.

The first numerical collection and first validation-log failure are retained. See FINDINGS.md for the exact terminal-log append boundary. Manual spoken screen-reader, exhaustive contrast, OS reduced-motion and Lighthouse checks remain incomplete. No outreach is sent.
