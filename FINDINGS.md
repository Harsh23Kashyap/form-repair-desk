# Retry-safe editing on released FormGym layouts

This is an editor integration study motivated by FormGym's iterative-correction interface. It is not a new visual agent, a FieldFinder reproduction, or evidence of improved end-to-end agent accuracy. The pinned release requires a local FieldFinder checkpoint, but its weights or download link were not identified in the checked release and focused search. That reproduction remains unrun.

We executed **21,264 authored operation schedules**, covering all **886 released Auto Loans fields**, all four synthetic personas and six fixed fault schedules. Five policies produced **106,320 actual source-action outcomes**. Every policy receives the same explicit target field, annotated center, operation ID, revision and value. Giving annotated centers is privileged; localization is not being tested.

| Policy | Document-macro logical revision consistency |
| --- | ---: |
| Unchanged source append | 16.7% |
| Operation-ID cache | 33.3% |
| Arrival-order field replacement | 66.7% |
| Revision ledger | 100.0% |
| Conventional maximum-revision reference | 100.0% |

The primary ledger-minus-arrival difference was **33.3 percentage points**. This occurs in the two deliberately stale-write schedules out of six. It is expected from the revision rule, not a measured rate of natural agent failure. The ledger exactly matched the conventional maximum-revision reference in all 21,264 cases, with **zero target-mark disagreements**. No superiority to conventional revision storage is claimed. There is no population confidence interval for this fixed authored census.

The exact schedules are clean write, same-ID retry, new-ID retry at the same revision, correction, delayed retry after correction and a fresh-ID old revision arriving last. All other-field mark bodies remained unchanged. This is a property of target-scoped replacement in this integration, not proof of safety under wrong target identities, wrong values or failed localization. Those are outside this experiment.

Logical state is deliberately separated from the original source evaluator. We construct desired values from raw source accessors, with simple type handling rather than a full display formatter. **78 of 3,544 clean target/persona cases were rejected by the original evaluator** despite matching the requested logical write. Duration accessors, for example, return raw month counts while the evaluator expects a duration phrase. These are limitations of this diagnostic's value construction, not evidence that the paper's reported pipeline has that failure rate. All such cases remain in the census. There were no evaluator exceptions.

The independent validator reconstructed expected policy states, all text bounding boxes, center admission lists and non-target hashes for every case-policy. Exact Fraction arithmetic independently checked document/scenario counts and primary differences. Source semantic outcomes were retained, not independently reimplemented across all domain-specific parsers. This is an independent computation within the same pinned source/Pillow environment, not outside replication.

The original source methods and annotations are unchanged. A first import failed because the source hardcodes a Linux font path. A narrow resource resolver redirected only that lookup to a hash-pinned copy of the same DejaVu Serif font on macOS, then restored the resolver. Both failure and adaptation are retained. The runtime is therefore adapted, not claimed identical to the paper environment.

Form Repair replays these saved operations, compares all controls, shows separate logical/source judgments, previews undo locally and exports source-bound review records. It draws an annotation schematic, not original PDF imagery. An undo preview has no saved evaluation and does not change the scientific records. No actual signatures, form submissions, emails or model inference are performed.
