export function scoresFor(run, budget) {
  const row = run.budgets.find((r) => r.validation_budget === budget);
  if (!row) throw new Error("Unknown validation budget");
  return row;
}
export function rulePath(run, candidate, row) {
  const c = run.candidates[candidate];
  if (!c || !run.test_ids.includes(row)) throw new Error("Invalid saved case");
  let value = run.constants.at(-1);
  const path = [
    {
      rule: 0,
      group: "Global initialization",
      active: true,
      prediction: value,
    },
  ];
  c.rules.slice(1).forEach(([g, h], i) => {
    const active = run.group_masks[g][row];
    if (active) value = c.step * run.constants[h] + (1 - c.step) * value;
    path.push({
      rule: i + 1,
      group: run.group_labels[g],
      active,
      prediction: value,
    });
  });
  return path;
}
export function comparisonExport(run, budget, criterion, row) {
  const b = scoresFor(run, budget),
    selected = b.selected[criterion];
  if (!selected) throw new Error("Unknown criterion");
  return {
    scope:
      "Saved-cohort comparison; user exploration does not retrain or create new observations. Held-out outcomes were not used by the criterion.",
    source_pin: "e9d35e356f46bff950bc756398015e55376558cd",
    source_run_sha256: run.source_run_sha256,
    dataset: run.dataset,
    seed: run.seed,
    validation_budget: budget,
    actual_validation_rows: b.actual_validation_rows,
    criterion,
    group_labels: run.group_labels,
    group_bounds: run.group_bounds,
    group_counts: b.group_counts,
    all_candidate_validation_scores: b.validation_scores,
    selected,
    candidate: run.candidates[selected.candidate],
    case: {
      row,
      features: run.features[row],
      scaled_target: run.target[row],
      raw_target: run.raw_target[row],
      rule_path: rulePath(run, selected.candidate, row),
    },
  };
}
