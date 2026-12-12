# Form Repair

An editor reliability extension related to FormGym: source-bound retry traces, conventional controls and a practical review workbench.

[Website](https://harsh23kashyap.github.io/form-repair-desk/) · [Findings](FINDINGS.md) · [Frozen protocol](PROTOCOL.md) · [Attribution](ATTRIBUTION.md)

The revision ledger and conventional maximum-revision reference produce identical target marks across 21,264 authored schedules. Both reach 100% logical revision consistency, compared with 66.7% for arrival-order replacement under these deliberately stale/repeated writes. This is an integration diagnostic, not improved agent accuracy or a new state-management algorithm. FieldFinder's required trained checkpoint was not identified in the checked release; no FieldFinder or end-to-end agent result is claimed.

## Reproduce

Python 3.11, `pip install -r requirements.txt`. Acquire https://github.com/mtoles/formgym at 541d2761326d9738dc82444d8ebffba49aa4b0b4 into `sources/upstream`. The selected original files and ten annotation bodies are bound in SOURCE_MANIFEST.json. Acquire DejaVuSerif.ttf from the matplotlib 3.10.3 distribution into `sources/DejaVuSerif.ttf`, verifying the hash in results/preflight.json. It is a resource-path compatibility adaptation for the source's hardcoded Linux path, not a modified source method.

Run `python study/preflight.py` to observe the original font-path failure on macOS, then `python study/preflight.py --adapt-font`. In a fresh results directory, run `python study/run.py`; it refuses an existing execution start. Run `python study/validate.py`, `python study/analyze.py` and `python study/validate_analysis.py`. The analyzer refuses to replace its first result. All original first outputs, source action states and provenance are retained; source code, profiles and PDF images are acquired separately rather than copied wholesale.

`python study/build_site.py` projects the validated cases into 40 lazy-loaded review files. `python study/check_release.py` checks every public projection and original scientific hash. `node study/check_browser.mjs` checks actual browser replay, undo and export helpers. Serve `website/` over HTTP. CI validates saved records; it does not repeat collection.

The application presents numeric annotation geometry and synthetic values. It is not a form-submission product and does not render real signatures. Manual spoken-screen-reader, exhaustive contrast, OS reduced-motion and Lighthouse checks remain incomplete. No outreach is sent.
