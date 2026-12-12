import { scoresFor, rulePath, comparisonExport } from "./selection.mjs";
const $ = (id) => document.getElementById(id),
  names = {
    global: "Global mean",
    worst: "Worst group",
    shrink: "Support-shrunk",
    ucb: "Conservative bound",
  };
const descriptions = {
  global:
    "Choose the lowest mean squared validation loss across all rows. Group errors may be hidden by the average.",
  worst:
    "Choose the lowest maximum group MSE among groups with observed validation rows. Missing groups remain unmeasured.",
  shrink:
    "Shrink each group MSE toward global MSE with a fixed pseudocount of 32, then minimize the maximum. This is the proposed selection score, not a guarantee.",
  ucb: "Minimize a clipped Hoeffding-style upper score across groups; an empty group receives 1. This conservative control is not an end-to-end deployment certificate.",
};
let index,
  run,
  criterion = "worst",
  reveal = false,
  position = 0,
  timer = null,
  ticket = 0;
const fmt = (x) => Number(x).toFixed(5),
  short = (c) => `${c.method} · step ${c.step} · λ ${c.epsilon}`;
const featureNames = {
  airfoil: ["Frequency", "Attack angle"],
  concrete: ["Cement", "Slag"],
  energy: ["Relative compactness", "Surface area"],
  yacht: ["Buoyancy position", "Prismatic coefficient"],
};
function groupName(name) {
  const match = /^feature(\d)-quartile(\d)$/.exec(name);
  return match
    ? `${featureNames[run.dataset][Number(match[1])]} · quartile ${Number(match[2]) + 1}`
    : name;
}
function stop() {
  clearInterval(timer);
  timer = null;
  $("play").textContent = "Play rules";
}
function svgNode(tag, attrs = {}, text = "") {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
  el.textContent = text;
  return el;
}
function drawScores(values, selected) {
  const svg = $("chart");
  svg.replaceChildren();
  const min = 0,
    max = Math.max(...values, 0.0001) * 1.12;
  svg.append(
    svgNode("line", { x1: 50, y1: 200, x2: 620, y2: 200, class: "axis" }),
  );
  for (let t = 0; t <= 4; t++) {
    const v = (max * t) / 4,
      y = 200 - (v / max) * 160;
    svg.append(
      svgNode("line", { x1: 50, y1: y, x2: 620, y2: y, class: "axis" }),
      svgNode("text", { x: 42, y: y + 5, "text-anchor": "end" }, v.toFixed(3)),
    );
  }
  values.forEach((v, i) => {
    const x = 62 + i * 23.8,
      y = 200 - (v / max) * 160;
    svg.append(
      svgNode("line", {
        x1: x,
        x2: x,
        y1: 200,
        y2: y,
        stroke: i === selected ? "#a13e29" : "#a5b3a7",
        "stroke-width": i === selected ? 4 : 2,
      }),
      svgNode("circle", {
        cx: x,
        cy: y,
        r: i === selected ? 6 : 4,
        fill: i === selected ? "#a13e29" : "#63796b",
      }),
    );
    if (i % 4 === 0 || i === selected)
      svg.append(
        svgNode("text", { x, y: 222, "text-anchor": "middle" }, String(i + 1)),
      );
  });
  svg.append(
    svgNode(
      "text",
      { x: 335, y: 247, "text-anchor": "middle" },
      "Candidate number · lower criterion score is preferred",
    ),
  );
}
function renderCase() {
  if (!run) return;
  const b = scoresFor(run, $("budget").value),
    ci = b.selected[criterion].candidate,
    row = Number($("case").value),
    path = rulePath(run, ci, row);
  position = Math.min(position, path.length - 1);
  const svg = $("rule-chart");
  svg.replaceChildren();
  svg.append(
    svgNode("line", { x1: 42, y1: 180, x2: 495, y2: 180, class: "axis" }),
  );
  for (let k = 0; k <= 4; k++) {
    const y = 180 - k * 0.25 * 140;
    svg.append(
      svgNode(
        "text",
        { x: 33, y: y + 5, "text-anchor": "end" },
        (k * 0.25).toFixed(2),
      ),
    );
  }
  const denom = Math.max(1, path.length - 1),
    points = path
      .slice(0, position + 1)
      .map((p, i) => `${48 + (i / denom) * 440},${180 - p.prediction * 140}`)
      .join(" ");
  svg.append(
    svgNode("polyline", {
      points,
      fill: "none",
      stroke: "#a13e29",
      "stroke-width": 3,
    }),
  );
  const current = path[position];
  svg.append(
    svgNode("circle", {
      cx: 48 + (position / denom) * 440,
      cy: 180 - current.prediction * 140,
      r: 6,
      fill: "#a13e29",
    }),
    svgNode(
      "text",
      { x: 265, y: 220, "text-anchor": "middle" },
      `Rule ${position} of ${path.length - 1} · scaled prediction`,
    ),
  );
  $("rule-state").textContent =
    `Rule ${position}: ${groupName(current.group)}. ${current.active ? "Matches this case." : "Does not match; prediction stays unchanged."} Prediction ${fmt(current.prediction)}.`;
  $("case-detail").textContent =
    `Dataset row ${row}; held-out scaled target ${fmt(run.target[row])}; final saved prediction ${fmt(run.candidates[ci].predictions[row])}. The curve replays the fitted rules; it does not refit a model.`;
  $("next-rule").disabled = position === path.length - 1;
  $("play").disabled = path.length === 1;
}
function render() {
  if (!run) return;
  stop();
  const b = scoresFor(run, $("budget").value),
    selected = b.selected[criterion],
    c = run.candidates[selected.candidate];
  $("criterion-description").textContent = descriptions[criterion];
  document
    .querySelectorAll("[data-criterion]")
    .forEach((el) =>
      el.setAttribute(
        "aria-pressed",
        String(el.dataset.criterion === criterion),
      ),
    );
  $("support-note").textContent =
    `${b.actual_validation_rows} validation rows; ${b.empty_validation_groups} groups have no observed rows. Groups overlap, so counts do not sum to the budget.`;
  $("counts").replaceChildren();
  b.group_counts.forEach((n, i) => {
    const box = document.createElement("div");
    box.className = "count";
    const label = document.createElement("span");
    label.textContent = groupName(run.group_labels[i]);
    const value = document.createElement("strong");
    value.textContent = n;
    const bar = document.createElement("i"),
      fill = document.createElement("span");
    fill.style.width = `${(n / b.actual_validation_rows) * 100}%`;
    bar.append(fill);
    box.append(label, value, bar);
    $("counts").append(box);
  });
  $("chosen").textContent =
    `Candidate ${selected.candidate + 1} · ${names[criterion]}`;
  $("chosen-note").textContent =
    `${short(c)} · validation score ${fmt(selected.validation_score)}${c.source_cap_reached ? " · source cap reached; convergence not established" : ""}`;
  drawScores(b.validation_scores[criterion], selected.candidate);
  $("reveal").textContent = reveal
    ? "Hide held-out evaluation"
    : "Reveal held-out evaluation";
  $("reveal").setAttribute("aria-expanded", String(reveal));
  $("test").hidden = !reveal;
  $("test").replaceChildren();
  const ev = document.createElement("p");
  ev.className = "evaluation";
  ev.textContent = `${fmt(selected.test_worst)} worst-group MSE`;
  const ep = document.createElement("p");
  ep.textContent = `Global MSE ${fmt(selected.test_global)}; worst group excess over the best constant expert ${fmt(selected.test_worst_excess)}. These held-out values were not used to choose this model.`;
  $("test").append(ev, ep);
  $("candidate-rows").replaceChildren();
  run.candidates.forEach((c, i) => {
    const tr = document.createElement("tr");
    if (i === selected.candidate) tr.className = "chosen";
    for (const v of [
      i + 1,
      c.method,
      c.step,
      c.epsilon,
      fmt(b.validation_scores[criterion][i]),
      c.source_cap_reached ? "Reached" : "Not reached",
    ]) {
      const td = document.createElement("td");
      td.textContent = v;
      tr.append(td);
    }
    $("candidate-rows").append(tr);
  });
  position = 0;
  renderCase();
}
async function load() {
  stop();
  const own = ++ticket;
  run = null;
  $("loaded").hidden = true;
  $("error").hidden = true;
  $("loading").hidden = false;
  try {
    if (!index) {
      const response = await fetch("index.json");
      if (!response.ok) throw new Error("Index unavailable");
      index = await response.json();
    }
    const ref = index.runs.find(
      (r) =>
        r.dataset === $("dataset").value && r.seed === Number($("seed").value),
    );
    if (!ref) throw new Error("Unknown run");
    const response = await fetch(ref.file);
    if (!response.ok) throw new Error("Run unavailable");
    const buffer = await response.arrayBuffer();
    const digest = Array.from(
      new Uint8Array(await crypto.subtle.digest("SHA-256", buffer)),
      (x) => x.toString(16).padStart(2, "0"),
    ).join("");
    if (digest !== ref.sha256) throw new Error("Run hash mismatch");
    const data = JSON.parse(new TextDecoder().decode(buffer));
    if (own !== ticket) return;
    run = data;
    $("case").replaceChildren(
      ...run.test_ids.map((row) => {
        const option = document.createElement("option");
        option.value = row;
        option.textContent = `Row ${row} · target ${fmt(run.target[row])}`;
        return option;
      }),
    );
    $("loading").hidden = true;
    $("loaded").hidden = false;
    render();
  } catch (error) {
    if (own !== ticket) return;
    $("loading").hidden = true;
    $("error").hidden = false;
  }
}
for (let i = 0; i < 8; i++) {
  const o = document.createElement("option");
  o.value = i;
  o.textContent = i;
  $("seed").append(o);
}
for (const id of ["dataset", "seed"])
  $(id).addEventListener("change", () => {
    reveal = false;
    load();
  });
$("budget").addEventListener("change", () => {
  reveal = false;
  render();
});
document.querySelectorAll("[data-criterion]").forEach((el) =>
  el.addEventListener("click", () => {
    criterion = el.dataset.criterion;
    render();
  }),
);
$("reveal").addEventListener("click", () => {
  reveal = !reveal;
  render();
});
$("retry").addEventListener("click", load);
$("case").addEventListener("change", () => {
  stop();
  position = 0;
  renderCase();
});
$("next-rule").addEventListener("click", () => {
  stop();
  position++;
  renderCase();
});
$("play").addEventListener("click", () => {
  if (timer) {
    stop();
    return;
  }
  const path = rulePath(
    run,
    scoresFor(run, $("budget").value).selected[criterion].candidate,
    Number($("case").value),
  );
  if (position === path.length - 1) position = 0;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    position = Math.min(position + 1, path.length - 1);
    renderCase();
    return;
  }
  timer = setInterval(() => {
    position++;
    renderCase();
    if (position >= path.length - 1) stop();
  }, 300);
  $("play").textContent = "Pause rules";
});
$("export").addEventListener("click", () => {
  const body = comparisonExport(
      run,
      $("budget").value,
      criterion,
      Number($("case").value),
    ),
    blob = new Blob([JSON.stringify(body, null, 2)], {
      type: "application/json",
    }),
    url = URL.createObjectURL(blob),
    a = document.createElement("a");
  a.href = url;
  a.download = `validation-${run.dataset}-${run.seed}-${$("budget").value}-${criterion}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
load();
