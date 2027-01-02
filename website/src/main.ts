import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Unit {
  set: string; seed: number; lambda: number;
  single_nmi: number; best_nmi: number; single_objective: number; best_objective: number;
  single_k: number; best_k: number; km1_nmi: number;
}
interface Study extends StudyData {
  sets: string[];
  analysis: { estimate: number; ci95: [number, number]; units: number; per_set: Record<string, number> };
  set_means: Record<string, { dp_single_nmi: number; dp_best10_nmi: number; km_one_init_nmi: number }>;
  units: Unit[];
}

const NAMES: Record<string, string> = {
  wine: "Wine", iris: "Iris", pima: "Pima", soybean: "Soybean", car: "Car",
  balance: "Balance Scale", breast_cancer: "Breast Cancer", vehicle: "Vehicle",
};
const PREFS_KEY = "dpmeans-order-prefs";
const TIE = 0.01;

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmt = (x: number, d = 4) => x.toFixed(d);
const signed = (x: number, d = 4) => (x > 0 ? "+" : "") + x.toFixed(d);
const svgEl = (tag: string, attrs: Record<string, string | number>) => {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  return el;
};

let data: Study;
let current = { set: "iris", seed: 0 };
let playback: Playback | undefined;

function claimText(id: string): string {
  return data.claims.find((c) => c.id === id)?.text ?? "";
}

function unitsOf(set: string): Unit[] {
  return data.units.filter((u) => u.set === set).sort((a, b) => a.seed - b.seed);
}

function drawStrip(): void {
  const svg = $<SVGSVGElement & HTMLElement>("#strip") as unknown as SVGSVGElement;
  svg.replaceChildren();
  const order = [...data.sets].sort((a, b) => data.analysis.per_set[b] - data.analysis.per_set[a]);
  const W = 520, left = 128, right = 24, rowH = 34, top = 44, H = top + order.length * rowH + 36;
  const lo = -0.03, hi = 0.03;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.append(svgEl("rect", { x: x(-TIE), y: top - 8, width: x(TIE) - x(-TIE), height: order.length * rowH + 8, class: "band" }));
  for (const t of [-0.02, -0.01, 0, 0.01, 0.02]) {
    svg.append(svgEl("line", { x1: x(t), x2: x(t), y1: top - 8, y2: top + order.length * rowH, class: t === 0 ? "zero" : "grid" }));
    const lab = svgEl("text", { x: x(t), y: H - 12, class: "tick", "text-anchor": "middle" });
    lab.textContent = t === 0 ? "0" : signed(t, 2);
    svg.append(lab);
  }
  const [c0, c1] = data.analysis.ci95;
  svg.append(svgEl("line", { x1: x(c0), x2: x(c1), y1: 18, y2: 18, class: "ci" }));
  svg.append(svgEl("circle", { cx: x(data.analysis.estimate), cy: 18, r: 5, class: "est" }));
  const all = svgEl("text", { x: left - 10, y: 22, class: "row-label", "text-anchor": "end" });
  all.textContent = "All 8 sets";
  svg.append(all);
  order.forEach((s, i) => {
    const y = top + i * rowH + rowH / 2;
    const g = svgEl("g", { class: "row" + (s === current.set ? " on" : ""), "data-set": s });
    g.append(svgEl("rect", { x: 0, y: y - rowH / 2, width: W, height: rowH, class: "hit" }));
    g.append(svgEl("line", { x1: left, x2: W - right, y1: y, y2: y, class: "rule" }));
    const label = svgEl("text", { x: left - 10, y: y + 5, class: "row-label", "text-anchor": "end" });
    label.textContent = NAMES[s];
    g.append(label);
    g.append(svgEl("circle", { cx: x(data.analysis.per_set[s]), cy: y, r: 6, class: "dot" }));
    g.addEventListener("click", () => select(s, unitsOf(s)[0].seed, true));
    svg.append(g);
  });
  $("#phone-strip").replaceChildren(...order.map((set) => {
    const value = data.analysis.per_set[set];
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.set = set;
    const name = document.createElement("span");
    name.textContent = NAMES[set];
    const result = document.createElement("span");
    result.textContent = signed(value);
    const track = document.createElement("span");
    track.className = "nmi-track";
    track.setAttribute("aria-hidden", "true");
    track.style.setProperty("--band-start", `${100 * (-TIE - lo) / (hi - lo)}%`);
    track.style.setProperty("--band-end", `${100 * (TIE - lo) / (hi - lo)}%`);
    track.style.setProperty("--position", `${Math.min(100, Math.max(0, 100 * (value - lo) / (hi - lo)))}%`);
    button.append(name, result, track);
    button.addEventListener("click", () => select(set, unitsOf(set)[0].seed, true));
    item.append(button);
    return item;
  }));
  $("#strip-note").textContent = `Top row: overall mean ${signed(data.analysis.estimate)} with its 95% interval ${signed(c0)} to ${signed(c1)}.`;
}

function renderUnit(): void {
  const u = data.units.find((v) => v.set === current.set && v.seed === current.seed)!;
  const rows: [string, string, string][] = [
    ["NMI against class labels", fmt(u.single_nmi), fmt(u.best_nmi)],
    ["DP-means objective", u.single_objective.toFixed(1), u.best_objective.toFixed(1)],
    ["Clusters found", String(u.single_k), String(u.best_k)],
  ];
  const body = $("#unit-rows");
  body.replaceChildren(...rows.map(([m, a, b]) => {
    const tr = document.createElement("tr");
    const th = document.createElement("th"); th.scope = "row"; th.textContent = m;
    const td1 = document.createElement("td"); td1.textContent = a;
    const td2 = document.createElement("td"); td2.textContent = b;
    tr.append(th, td1, td2);
    return tr;
  }));
  $("#unit-cap").textContent = `${NAMES[u.set]}, split seed ${u.seed}, lambda ${u.lambda.toFixed(2)}`;
  const diff = u.best_nmi - u.single_nmi;
  const lower = u.best_objective < u.single_objective;
  $("#result").textContent = diff === 0
    ? `${NAMES[u.set]}, split ${u.seed}: no NMI change. ${lower ? "Best of 10 found a lower objective with the same NMI." : "Best of 10 found the same objective."}`
    : `${NAMES[u.set]}, split ${u.seed}: best of 10 minus single order is ${signed(diff)} NMI${Math.abs(diff) <= TIE ? ", inside the tie margin" : ""}; objective ${lower ? "lower" : "not lower"}.`;
  const setMean = data.analysis.per_set[u.set];
  $("#compare").textContent = `Mean change for ${NAMES[u.set]} over its 20 splits: ${signed(setMean)}. One-init k-means on this split scored ${fmt(u.km1_nmi)} NMI.`;
  document.querySelectorAll<HTMLButtonElement>("#phone-strip button").forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset.set === u.set));
  });
  document.querySelectorAll("#strip .row").forEach((g) => g.classList.toggle("on", g.getAttribute("data-set") === u.set));
}

function fillSeeds(): void {
  const pick = $<HTMLSelectElement>("#seed-pick");
  pick.replaceChildren(...unitsOf(current.set).map((u) => new Option(String(u.seed), String(u.seed))));
  pick.value = String(current.seed);
}

function select(set: string, seed: number, resetPlay = false): void {
  current = { set, seed };
  $<HTMLSelectElement>("#set-pick").value = set;
  fillSeeds();
  renderUnit();
  writePrefs(PREFS_KEY, current);
  if (resetPlay) setupPlayback();
}

function setupPlayback(): void {
  playback?.pause();
  const seeds = unitsOf(current.set).map((u) => u.seed);
  playback = new Playback(seeds.length, 600, (i) => {
    current.seed = seeds[i];
    $<HTMLSelectElement>("#seed-pick").value = String(seeds[i]);
    renderUnit();
  }, (s) => { $("#playstate").textContent = s; });
  playback.jump(Math.max(0, seeds.indexOf(current.seed)));
}

function render(d: StudyData): void {
  data = d as Study;
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => { el.textContent = claimText(el.dataset.claim!); });
  const example = unitsOf("iris").find((u) => u.best_nmi !== u.single_nmi) ?? unitsOf("iris")[0];
  const saved = readPrefs(PREFS_KEY, { set: "iris", seed: example.seed });
  const valid = data.units.some((u) => u.set === saved.set && u.seed === saved.seed);
  current = valid ? { set: saved.set, seed: saved.seed } : { set: "iris", seed: example.seed };
  const setPick = $<HTMLSelectElement>("#set-pick");
  setPick.replaceChildren(...data.sets.map((s) => new Option(NAMES[s], s)));
  drawStrip();
  select(current.set, current.seed, true);
  setPick.onchange = () => select(setPick.value, unitsOf(setPick.value)[0].seed, true);
  $<HTMLSelectElement>("#seed-pick").onchange = (e) => { select(current.set, Number((e.target as HTMLSelectElement).value)); setupPlayback(); };
  const play = $<HTMLButtonElement>("#play");
  if (reducedMotion.matches) play.hidden = true;
  play.onclick = () => playback?.play();
  $<HTMLButtonElement>("#pause").onclick = () => playback?.pause();
  $<HTMLButtonElement>("#export").onclick = () => {
    const u = data.units.find((v) => v.set === current.set && v.seed === current.seed)!;
    downloadJson(`dpmeans-${u.set}-split-${u.seed}.json`, {
      unit: u,
      nmi_difference: u.best_nmi - u.single_nmi,
      set_mean_difference: data.analysis.per_set[u.set],
      source: "results/extension-a1/extension.json",
    }, data, ["C1", "C4"]);
  };
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
