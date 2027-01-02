import { selectedCase, stateAt, exportReview } from "./replay.mjs";
const $ = (id) => document.getElementById(id),
  names = {
    source_append: "Source append",
    operation_cache: "Operation-ID cache",
    arrival_replace: "Arrival-order replacement",
    revision_ledger: "Revision ledger",
    max_revision_reference: "Maximum-revision reference",
  },
  statusNames = {
    applied: "Write applied",
    duplicate_id: "Repeated operation ID ignored",
    stale_revision: "Old revision rejected",
    idempotent_retry: "Same revision/value: no extra write",
    revision_conflict: "Revision conflict: state retained",
    no_target_write_yet: "No target write yet",
    offline_reference_available_at_final_step:
      "Offline control: inspect final step",
    exploratory_undo: "Local undo preview — not evaluated",
  };
let index,
  world,
  current,
  step = 0,
  undo = false,
  timer = null,
  ticket = 0;
function stop() {
  clearInterval(timer);
  timer = null;
  $("play").textContent = "Play trace";
}
function node(tag, attrs = {}, text = "") {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
  el.textContent = text;
  return el;
}
function drawMap() {
  const svg = $("map");
  svg.replaceChildren();
  svg.setAttribute("viewBox", `0 0 ${world.width} ${world.height}`);
  world.fields.forEach((f, i) => {
    const b = f.bbox,
      rect = node("rect", {
        x: b.x * world.width,
        y: b.y * world.height,
        width: b.w * world.width,
        height: b.h * world.height,
        class: `field-box ${i === Number($("field").value) ? "selected" : ""}`,
      });
    rect.append(node("title", {}, `${i + 1}. ${f.name}`));
    svg.append(rect);
  });
}
function panel(prefix, policy, localUndo = false) {
  const s = stateAt(current, policy, step, localUndo),
    out = current.policies[policy];
  $(prefix + "-action").textContent = statusNames[s.status] || s.status;
  $(prefix + "-action").classList.toggle(
    "reject",
    [
      "stale_revision",
      "duplicate_id",
      "idempotent_retry",
      "revision_conflict",
    ].includes(s.status),
  );
  const box = $(prefix + "-marks");
  box.replaceChildren();
  if (!s.marks.length) {
    const p = document.createElement("p");
    p.className = "empty";
    p.textContent = "No target marks in this displayed state.";
    box.append(p);
  }
  s.marks.forEach((m, i) => {
    const p = document.createElement("div");
    p.className = "mark";
    p.textContent = `Layer ${i + 1}: ${m.value === "" ? "[intentional blank]" : m.value}`;
    box.append(p);
  });
  $(prefix + "-result").textContent = s.evaluated
    ? `Logical revision: ${s.logical_correct ? "matches" : "does not match"}. Source evaluator: ${s.source_accepted === null ? "error" : s.source_accepted ? "accepts" : "rejects"}. Other-field mark bodies ${out.non_target_marks_unchanged ? "unchanged" : "changed"}.`
    : "This displayed state has no saved final evaluation. Mark layers are listed separately; their source centers remain unchanged.";
}
function render() {
  if (!world) return;
  current = selectedCase(world, Number($("field").value), $("scenario").value);
  step = Math.min(step, current.operations.length);
  const f = world.fields[current.field_index],
    baseline = $("baseline").value;
  $("case-title").textContent = f.name
    .replace(/([a-z])([A-Z])/g, "$1 $2")
    .replaceAll("_", " ");
  $("baseline-title").textContent = names[baseline];
  $("step").textContent = `Event ${step} / ${current.operations.length}`;
  $("previous").disabled = step === 0;
  $("next").disabled = step === current.operations.length;
  $("undo").disabled =
    step !== current.operations.length ||
    !current.policies.revision_ledger.undo_snapshots.length;
  $("undo").textContent = undo
    ? "Return to recorded state"
    : "Explore undo of last accepted write";
  $("undo-note").textContent = undo
    ? "Local undo preview: the saved study is unchanged. No source score is assigned to this preview."
    : "";
  $("events").replaceChildren();
  current.operations.forEach((op, i) => {
    const li = document.createElement("li");
    if (i + 1 === step) li.className = "current";
    const strong = document.createElement("strong");
    strong.textContent = `${i + 1}. revision ${op.revision}`;
    const text = document.createElement("span");
    text.textContent = `${op.operation_id}: ${op.value === "" ? "[intentional blank]" : op.value}`;
    li.append(strong, text);
    $("events").append(li);
  });
  panel("baseline", baseline);
  panel("ledger", "revision_ledger", undo);
  drawMap();
  $("field-note").textContent =
    `Field ${current.field_index + 1} of ${world.fields.length}. Desired logical value: ${f.value === "" ? "[intentional blank]" : f.value}. Raw source value; not a model prediction.`;
  const b = f.bbox;
  $("geometry").textContent =
    `Normalized field box: x ${b.x.toFixed(5)}, y ${b.y.toFixed(5)}, width ${b.w.toFixed(5)}, height ${b.h.toFixed(5)}. Source placements use its supplied center. The layout map is schematic; text layers here are an explanatory list rather than a pixel-faithful rendering.`;
}
function reset() {
  stop();
  step = 0;
  undo = false;
  render();
}
function aggregates() {
  const a = index.analysis;
  $("finding-title").textContent = "Matches a conventional revision store.";
  const p = document.createElement("p");
  p.textContent = `${a.schedules.toLocaleString()} authored schedules across 886 fields and four synthetic personas; ${a.case_policies.toLocaleString()} source-action policy outcomes checked. The ledger and maximum-revision reference produced identical target marks in every case.`;
  const region = document.createElement("div");
  region.className = "aggregate-scroll";
  region.tabIndex = 0;
  region.setAttribute("role", "region");
  region.setAttribute(
    "aria-label",
    "Finite census policy comparison, scroll horizontally",
  );
  const table = document.createElement("table"),
    caption = document.createElement("caption");
  caption.textContent =
    "Final logical revision consistency · equal document weight · authored faults";
  table.append(caption);
  const thead = document.createElement("thead"),
    hr = document.createElement("tr");
  for (const text of ["Policy", "Correct logical state"]) {
    const th = document.createElement("th");
    th.textContent = text;
    hr.append(th);
  }
  thead.append(hr);
  table.append(thead);
  const body = document.createElement("tbody");
  for (const policy of a.policies) {
    const tr = document.createElement("tr"),
      th = document.createElement("th"),
      td = document.createElement("td");
    th.textContent = names[policy];
    td.textContent = `${(a.document_macro_rates[policy] * 100).toFixed(1)}%`;
    tr.append(th, td);
    body.append(tr);
  }
  table.append(body);
  region.append(table);
  $("aggregate").replaceChildren(p, region);
  $("validation-note").textContent =
    "The independent checker reconstructed all 106,320 expected policy states, source text bounding boxes and center admission lists, and exact document/scenario counts. Raw source-accessor strings are not always valid display formats: 78 of 3,544 clean target/persona cases were rejected by the source evaluator, despite matching the logical write. These are kept rather than counted as successful form completion.";
}
async function load() {
  stop();
  const own = ++ticket;
  world = null;
  $("loaded").hidden = true;
  $("error").hidden = true;
  $("loading").hidden = false;
  try {
    if (!index) {
      const response = await fetch("index.json");
      if (!response.ok) throw new Error("Index unavailable");
      index = await response.json();
      aggregates();
    }
    const ref = index.worlds.find(
      (r) =>
        r.doc === $("doc").value && r.persona === Number($("persona").value),
    );
    if (!ref) throw new Error("Unknown saved world");
    const response = await fetch(ref.file);
    if (!response.ok) throw new Error("World unavailable");
    const bytes = await response.arrayBuffer(),
      hash = Array.from(
        new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
        (v) => v.toString(16).padStart(2, "0"),
      ).join("");
    if (hash !== ref.sha256) throw new Error("World hash mismatch");
    const unpacked = await new Response(
      new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip")),
    ).arrayBuffer();
    const data = JSON.parse(new TextDecoder().decode(unpacked));
    if (own !== ticket) return;
    world = data;
    $("field").replaceChildren(
      ...world.fields.map((f, i) => {
        const o = document.createElement("option");
        o.value = i;
        o.textContent = `${i + 1}. ${f.name}`;
        return o;
      }),
    );
    $("loading").hidden = true;
    $("loaded").hidden = false;
    reset();
  } catch (error) {
    if (own !== ticket) return;
    $("loading").hidden = true;
    $("error").hidden = false;
  } finally {
    if (own === ticket && document.documentElement.hasAttribute("data-evidence-loading")) {
      document.documentElement.removeAttribute("data-evidence-loading");
      if (["#finding", "#evidence"].includes(location.hash)) {
        $(location.hash.slice(1)).scrollIntoView({ behavior: "instant" });
      }
    }
  }
}
for (let i = 0; i < 10; i++) {
  const o = document.createElement("option");
  o.value = `al_${i}_0`;
  o.textContent = `Released layout ${i + 1}`;
  $("doc").append(o);
}
for (let i = 0; i < 4; i++) {
  const o = document.createElement("option");
  o.value = i;
  o.textContent = `Persona ${i + 1}`;
  $("persona").append(o);
}
for (const id of ["doc", "persona"]) $(id).addEventListener("change", load);
for (const id of ["field", "scenario", "baseline"])
  $(id).addEventListener("change", reset);
$("retry").addEventListener("click", load);
$("previous").addEventListener("click", () => {
  stop();
  undo = false;
  step--;
  render();
});
$("next").addEventListener("click", () => {
  stop();
  undo = false;
  step++;
  render();
});
$("undo").addEventListener("click", () => {
  stop();
  undo = !undo;
  render();
});
$("play").addEventListener("click", () => {
  if (timer) {
    stop();
    return;
  }
  undo = false;
  if (step === current.operations.length) step = 0;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    step++;
    render();
    return;
  }
  timer = setInterval(() => {
    step++;
    render();
    if (step >= current.operations.length) stop();
  }, 700);
  $("play").textContent = "Pause trace";
});
$("export").addEventListener("click", () => {
  const data = exportReview(world, current, $("baseline").value, step, undo),
    url = URL.createObjectURL(
      new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }),
    ),
    a = document.createElement("a");
  a.href = url;
  a.download = `form-review-${world.doc}-p${world.persona}-f${current.field_index}-${current.scenario}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
load();
