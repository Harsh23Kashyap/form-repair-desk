export function selectedCase(world, fieldIndex, scenario) {
  const c = world.cases.find(
    (c) => c.field_index === fieldIndex && c.scenario === scenario,
  );
  if (!c) throw new Error("Unknown saved case");
  return c;
}
export function stateAt(c, policy, step, undo = false) {
  const out = c.policies[policy];
  if (!out) throw new Error("Unknown policy");
  if (!Number.isInteger(step) || step < 0 || step > c.operations.length)
    throw new Error("Invalid trace step");
  if (undo) {
    if (
      policy !== "revision_ledger" ||
      step !== c.operations.length ||
      !out.undo_snapshots.length
    )
      throw new Error("Undo unavailable");
    return {
      marks: out.undo_snapshots.at(-1),
      status: "exploratory_undo",
      evaluated: false,
    };
  }
  if (step === 0)
    return { marks: [], status: "no_target_write_yet", evaluated: false };
  if (policy === "max_revision_reference" && step < c.operations.length)
    return {
      marks: [],
      status: "offline_reference_available_at_final_step",
      evaluated: false,
    };
  const e = out.events[policy === "max_revision_reference" ? 0 : step - 1];
  return {
    marks: e.marks,
    status: e.status,
    evaluated: step === c.operations.length,
    logical_correct:
      step === c.operations.length ? out.logical_revision_correct : null,
    source_accepted:
      step === c.operations.length ? out.source_evaluator_accepts : null,
  };
}
export function exportReview(world, c, baseline, step, undo) {
  return {
    scope:
      "Saved source-action replay of authored faults; annotated centers supplied; no model inference or actual form submission. Undo is exploratory and unevaluated.",
    source_pin: "541d2761326d9738dc82444d8ebffba49aa4b0b4",
    world_source_sha256: world.world_source_sha256,
    case_source_sha256: world.case_source_sha256,
    annotation_sha256: world.annotation_sha256,
    document: world.doc,
    synthetic_persona: world.persona,
    field: world.fields[c.field_index],
    scenario: c.scenario,
    operations: c.operations,
    step,
    baseline,
    local_undo: undo,
    displayed_baseline: stateAt(c, baseline, step),
    displayed_ledger: stateAt(c, "revision_ledger", step, undo),
    recorded_final_outcomes: c.policies,
  };
}
