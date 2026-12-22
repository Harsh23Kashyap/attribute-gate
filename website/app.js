"use strict";
const $ = (s) => document.querySelector(s),
  NS = "http://www.w3.org/2000/svg";
const labels = {
  native: "Native QuAC",
  "coverage-first": "Coverage first",
  "full-gate": "Full gate",
};
let study,
  data,
  visible = [],
  current = 0,
  policy = "native",
  queryIndex = 0,
  request = 0,
  stage = 0,
  timer = null,
  reviews = {};
const params = new URLSearchParams(location.search);
try {
  reviews = JSON.parse(localStorage.getItem("attribute-gate-reviews") || "{}");
} catch {}
function element(tag, attrs = {}, content) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (content !== undefined) e.textContent = content;
  return e;
}
function svg(tag, attrs = {}, content) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (content !== undefined) e.textContent = content;
  return e;
}
function label(c) {
  return `${c.module.replace("corpus_", "")}: ${c.class === "global" ? "" : c.class + "."}${c.function} · ${c.slot}`;
}
function record() {
  return data.arms[policy];
}
function stop() {
  if (timer !== null) clearInterval(timer);
  timer = null;
  $("#play").textContent = "Follow the evidence";
  $("#play").setAttribute("aria-pressed", "false");
}
function url() {
  history.replaceState(
    null,
    "",
    `?${new URLSearchParams({ case: current, module: $("#module").value, filter: $("#filter").value, policy })}`,
  );
}
function matches(c) {
  return (
    ($("#module").value === "all" || c.module === $("#module").value) &&
    ($("#filter").value === "all" ||
      ($("#filter").value === "abstained"
        ? c.gate_state === "abstained"
        : c.category === $("#filter").value))
  );
}
function filter() {
  stop();
  $("#review-open").disabled = true;
  visible = study.cases.filter(matches);
  $("#case").replaceChildren(
    ...visible.map((c) => new Option(label(c), String(c.index))),
  );
  $("#empty").hidden = !!visible.length;
  $("#result").hidden = !visible.length;
  $("#error").hidden = true;
  $("#prev").disabled = true;
  $("#next").disabled = true;
  if (!visible.length) {
    $("#case-label").textContent = "0 recorded slots in this view";
    request++;
    data = null;
    url();
    return;
  }
  if (!visible.some((c) => c.index === current)) current = visible[0].index;
  $("#case").value = String(current);
  load();
}
async function load() {
  stop();
  const token = ++request;
  data = null;
  $("#review-open").disabled = true;
  $("#error").hidden = true;
  $("#result").hidden = true;
  $("#case-label").textContent = "Loading saved evidence…";
  url();
  try {
    const r = await fetch(`data/${current}.json.gz`);
    if (!r.ok) throw Error(`HTTP ${r.status}`);
    const stream = r.body.pipeThrough(new DecompressionStream("gzip"));
    const next = JSON.parse(await new Response(stream).text());
    if (token !== request) return;
    data = next;
    queryIndex = 0;
    stage = 0;
    render();
    $("#result").hidden = false;
    $("#review-open").disabled = false;
  } catch (e) {
    if (token !== request) return;
    $("#error-text").textContent =
      `Saved evidence unavailable (${e.message}). No annotation result is shown. Retry when the data is available.`;
    $("#error").hidden = false;
  }
}
function render() {
  const c = study.cases[current];
  $("#case-label").textContent =
    `${visible.length} ${visible.length === 1 ? "slot" : "slots"} in this view · ${data.category} versus native · selected ${current + 1}/192`;
  $("#filename").textContent = c.module.replace("corpus_", "") + ".py";
  $("#source").textContent = data.source;
  $("#source-caption").textContent =
    `Annotation-stripped snapshot · function starts at line ${data.function_start_line} · selected slot: ${c.slot}`;
  $("#prev").disabled = visible.findIndex((x) => x.index === current) === 0;
  $("#next").disabled =
    visible.findIndex((x) => x.index === current) === visible.length - 1;
  renderPolicy();
  $("#arm-rows").replaceChildren(
    ...Object.entries(data.arms).map(([arm, r]) => {
      const tr = element("tr");
      for (const text of [
        labels[arm],
        r.prediction || "Abstained",
        r.state === "checked" ? String(r.new_diagnostics.length) : "—",
        r.state === "checked" ? String(r.baseline.diagnostics.length) : "—",
      ])
        tr.append(element("td", {}, text));
      return tr;
    }),
  );
  drawPairs();
}
function renderPolicy() {
  stop();
  const r = record();
  $("#prediction").textContent = r.prediction || "No suggestion";
  $("#outcome").textContent =
    r.state === "abstained"
      ? "Abstained. This is not a successful annotation."
      : r.state === "unrepresentable"
        ? "Could not represent this prediction in the checker fixture."
        : r.no_new_errors
          ? "No new checker diagnostics."
          : "Introduced new checker diagnostics.";
  $("#baseline").textContent =
    r.state === "checked"
      ? `${r.baseline.diagnostics.length} existing baseline diagnostics; ${r.annotated.diagnostics.length} after this annotation. ${r.zero_errors ? "The annotated fixture is error-free." : "The annotated fixture is not error-free."}`
      : "No checker acceptance is credited for this outcome.";
  $("#any-warning").hidden = !r.nested_any;
  $("#any-warning").textContent =
    "Contains Any. Part of this type remains unresolved and can suppress checking.";
  $("#diagnostics").replaceChildren(
    ...(r.new_diagnostics.length
      ? r.new_diagnostics
          .slice(0, 4)
          .map((e) =>
            element("p", {}, `Line ${e.line} · ${e.code}: ${e.message}`),
          )
      : [
          element(
            "p",
            {},
            r.state === "checked"
              ? "No new diagnostics in the saved comparison."
              : "Inspect the other policies or hold this slot for review.",
          ),
        ]),
  );
  $("#raw").textContent = JSON.stringify(
    {
      prediction: r.prediction,
      state: r.state,
      baseline: r.baseline || null,
      annotated: r.annotated || null,
      source_hashes: {
        baseline: r.baseline_source_sha256,
        annotated: r.annotated_source_sha256,
      },
    },
    null,
    2,
  );
  queryIndex = 0;
  $("#query").replaceChildren(
    ...r.root_matching_queries.map(
      (q, i) =>
        new Option(
          `Query ${q.query} · ${q.attributes.length} requested attributes`,
          String(i),
        ),
    ),
  );
  $("#query").disabled = !r.root_matching_queries.length;
  $("#trace-description").textContent = r.root_matching_queries.length
    ? "These recorded class queries contain this slot’s source root. Inspect the requirements and ranking without treating the score as a probability."
    : "No class-query call was matched to this slot root. Native inference may use a runtime-class shortcut, a fallback or another recursive context. No direct query trace is asserted.";
  renderQuery();
  saved();
  url();
}
function renderQuery() {
  const r = record(),
    q = r.root_matching_queries[queryIndex];
  $("#attributes").replaceChildren();
  $("#candidate-rows").replaceChildren();
  $("#candidates").hidden = !q;
  if (!q) {
    $("#query-status").textContent =
      "No directly matched query evidence for this slot.";
    drawFlow();
    return;
  }
  const attrs = q.attributes;
  for (const attr of attrs.slice(0, 12))
    $("#attributes").append(element("code", {}, attr));
  if (attrs.length > 12) {
    const detail = element("details"),
      summary = element(
        "summary",
        {},
        `All ${attrs.length} requested attributes`,
      );
    detail.append(summary, element("p", {}, attrs.join(", ")));
    $("#attributes").append(detail);
  }
  const retained = new Set(q.retained_indices);
  const chosen = [
    ...new Set([
      ...q.classes.map((_, i) => i).slice(0, 3),
      ...q.retained_indices.slice(0, 3),
    ]),
  ].slice(0, 6);
  for (const i of chosen) {
    const tr = element("tr");
    for (const v of [
      q.classes[i],
      q.scores[i].toFixed(3),
      `${q.coverage_counts[i]}/${attrs.length}`,
      retained.has(i) ? "Yes" : "No",
    ])
      tr.append(element("td", {}, v));
    $("#candidate-rows").append(tr);
  }
  $("#query-status").textContent =
    `${q.classes.length} ranked classes; ${q.retained_indices.length} retained by ${labels[policy]}. The native score threshold and recursive inference still apply. BM25 is not a correctness probability.`;
  drawFlow();
}
function drawFlow() {
  const el = $("#flow"),
    narrow = matchMedia("(max-width: 600px)").matches;
  el.replaceChildren();
  el.setAttribute("viewBox", narrow ? "0 0 320 264" : "0 0 650 116");
  const stages = ["Source", "Attribute evidence", "Suggestion", "Checker"];
  for (let i = 0; i < 4; i++) {
    const x = narrow ? 30 : 78 + i * 165,
      y = narrow ? 30 + i * 66 : 46;
    if (i < 3)
      el.append(
        svg("path", {
          d: narrow
            ? `M${x},${y + 23}V${y + 43}`
            : `M${x + 30},${y}H${x + 132}`,
          stroke: "var(--line)",
          "stroke-width": 2,
        }),
      );
    el.append(
      svg("circle", {
        cx: x,
        cy: y,
        r: narrow ? 20 : 24,
        fill: i === stage ? "var(--accent)" : "var(--panel)",
        stroke: "var(--accent)",
        "stroke-width": i === stage ? 3 : 1,
      }),
    );
    el.append(
      svg(
        "text",
        {
          x,
          y: y + 6,
          "text-anchor": "middle",
          "font-size": 16,
          fill: i === stage ? "var(--panel)" : "var(--ink)",
        },
        String(i + 1),
      ),
    );
    el.append(
      svg(
        "text",
        {
          x: narrow ? 64 : x,
          y: narrow ? y + 6 : 100,
          "text-anchor": narrow ? "start" : "middle",
          "font-size": narrow ? 18 : 14,
          fill: "var(--ink)",
        },
        stages[i],
      ),
    );
  }
  $("#step-status").textContent =
    `Step ${stage + 1}/4: ${stages[stage]}. Saved evidence, not a live checker execution.`;
}
matchMedia("(max-width: 600px)").addEventListener("change", drawFlow);
function step() {
  stage = (stage + 1) % 4;
  drawFlow();
}
function drawPairs() {
  const el = $("#pairs");
  el.replaceChildren();
  const names = { gain: "Gain", loss: "Loss", tie: "Tie" };
  for (const c of study.cases) {
    const x = 15 + (c.index % 24) * 35,
      y = 18 + Math.floor(c.index / 24) * 30;
    const shape = svg("rect", {
      x,
      y,
      width: 25,
      height: 19,
      rx: 2,
      fill:
        c.category === "gain"
          ? "var(--gain)"
          : c.category === "loss"
            ? "var(--loss)"
            : "var(--quiet)",
      stroke: c.index === current ? "var(--focus)" : "none",
      "stroke-width": 3,
      "data-case": c.index,
    });
    shape.append(svg("title", {}, `${label(c)} · ${names[c.category]}`));
    shape.addEventListener("click", () => {
      $("#module").value = "all";
      $("#filter").value = "all";
      current = c.index;
      filter();
    });
    el.append(shape);
  }
  for (const [i, name] of ["1 gain", "29 losses", "162 ties"].entries())
    el.append(
      svg(
        "text",
        { x: 15 + i * 270, y: 292, fill: "var(--ink)", "font-size": 17 },
        name,
      ),
    );
}
function saved() {
  const review = reviews[data.slot.id];
  $("#decision-status").textContent = review
    ? `Saved decision: ${review.decision === "hold" ? "hold for review" : labels[review.decision]}.`
    : "No personal review saved for this slot.";
}
$("#module").onchange = filter;
$("#filter").onchange = filter;
$("#case").onchange = () => {
  current = Number($("#case").value);
  load();
};
$("#prev").onclick = () => {
  const i = visible.findIndex((c) => c.index === current);
  if (i > 0) {
    current = visible[i - 1].index;
    $("#case").value = String(current);
    load();
  }
};
$("#next").onclick = () => {
  const i = visible.findIndex((c) => c.index === current);
  if (i < visible.length - 1) {
    current = visible[i + 1].index;
    $("#case").value = String(current);
    load();
  }
};
$("#retry").onclick = load;
document.querySelectorAll("[name=policy]").forEach(
  (e) =>
    (e.onchange = () => {
      policy = e.value;
      renderPolicy();
    }),
);
$("#query").onchange = () => {
  stop();
  queryIndex = Number($("#query").value);
  renderQuery();
};
$("#step").onclick = () => {
  stop();
  step();
};
$("#play").onclick = (event) => {
  if (timer !== null) {
    stop();
    return;
  }
  if (
    event.detail === 0 ||
    matchMedia("(prefers-reduced-motion: reduce)").matches
  ) {
    step();
    return;
  }
  stage = 0;
  drawFlow();
  $("#flow").scrollIntoView({ block: "nearest", behavior: "instant" });
  let remaining = 3;
  $("#play").textContent = "Pause evidence";
  $("#play").setAttribute("aria-pressed", "true");
  timer = setInterval(() => {
    step();
    if (--remaining <= 0) stop();
  }, 900);
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((e) => {
  if (!e[0].isIntersecting) stop();
}).observe($("#flow"));
matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change", stop);
$("#review-open").onclick = () => {
  if (!data) return;
  stop();
  const r = reviews[data.slot.id] || { decision: "hold", note: "" };
  $("#decision").value = r.decision;
  $("#note").value = r.note;
  $("#review").showModal();
};
$("#save").onclick = () => {
  reviews[data.slot.id] = {
    decision: $("#decision").value,
    note: $("#note").value,
  };
  try {
    localStorage.setItem("attribute-gate-reviews", JSON.stringify(reviews));
  } catch {
    $("#export-status").textContent =
      "Browser storage is unavailable. This session’s review is still included in exports.";
  }
  saved();
};
$("#export").onclick = () => {
  if (!data) return;
  stop();
  const review = {
    project: "Attribute Gate",
    research_revision: study.research_revision,
    scope: data.scope,
    evidence: data,
    viewed_policy: policy,
    viewed_query: record().root_matching_queries[queryIndex]?.query ?? null,
    personal_review: reviews[data.slot.id] || null,
  };
  const u = URL.createObjectURL(
    new Blob([JSON.stringify(review, null, 2) + "\n"], {
      type: "application/json",
    }),
  );
  const a = element("a", {
    href: u,
    download: `attribute-gate-slot-${current}.json`,
  });
  a.click();
  setTimeout(() => URL.revokeObjectURL(u), 1000);
  $("#export-status").textContent =
    "Exported the selected source, all three outcomes and your review.";
};
$("#theme").onclick = () => {
  const dark = document.body.classList.toggle("dark");
  $("#theme").textContent = dark ? "Light" : "Dark";
  $("#theme").setAttribute(
    "aria-label",
    `Switch to ${dark ? "light" : "dark"} theme`,
  );
};
$("#font").onclick = () => {
  $("#font").setAttribute(
    "aria-pressed",
    String(document.body.classList.toggle("large-text")),
  );
};
async function init() {
  try {
    const r = await fetch("study.json");
    if (!r.ok) throw Error(`HTTP ${r.status}`);
    study = await r.json();
    for (const m of [...new Set(study.cases.map((c) => c.module))].sort())
      $("#module").append(new Option(m.replace("corpus_", ""), m));
    if ([...$("#module").options].some((o) => o.value === params.get("module")))
      $("#module").value = params.get("module");
    if ([...$("#filter").options].some((o) => o.value === params.get("filter")))
      $("#filter").value = params.get("filter");
    const selected = Number(params.get("case"));
    current =
      params.has("case") &&
      Number.isInteger(selected) &&
      selected >= 0 &&
      selected < 192
        ? selected
        : study.cases.find((c) => c.category === "loss").index;
    if (Object.hasOwn(labels, params.get("policy")))
      policy = params.get("policy");
    $(`[name=policy][value="${policy}"]`).checked = true;
    $("#fresh-status").textContent =
      study.fresh_state === "pending"
        ? "A separate fresh execution is pending. First-run results are shown."
        : study.fresh_state;
    $("#loading").hidden = true;
    $("#app").hidden = false;
    filter();
  } catch (e) {
    $("#loading").replaceChildren();
    const message = element(
      "p",
      {},
      `Study index unavailable (${e.message}). No result is shown.`,
    );
    const retry = element("button", {}, "Retry study index");
    retry.onclick = init;
    $("#loading").append(message, retry);
  }
}
init();
