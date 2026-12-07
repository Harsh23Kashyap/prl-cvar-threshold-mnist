import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface RunRecord { correct_of_100: number; counted: boolean; clean_correct: boolean; source: string }
interface Case { pos: number; mnist_test_index: number; runs: Record<string, RunRecord> }
interface Group { id: string; label: string; cases: Case[] }
interface Chart { seeds: number[]; released: string[]; quantile: string[]; erm_seed0: string; released_mean: string; quantile_mean: string; difference: string[] }
interface Data extends StudyData { claims: { id: string; text: string; display_values: string[]; label: string }[]; chart: Chart; pass_at: number; groups: Group[]; example: number }
interface Prefs { compare: "erm" | "quantile"; seed: number; image: number }

const PREFS_KEY = "study-115-bench";
const ARM_NAME: Record<string, string> = { erm: "ERM", "prl-released": "PRL, released threshold rule", "prl-quantile": "PRL, exact 0.5 quantile threshold" };
const ARM_CLASS: Record<string, string> = { erm: "arm-erm", "prl-released": "arm-released", "prl-quantile": "arm-quantile" };
const RUN_ORDER = ["erm-s0", "prl-released-s0", "prl-released-s1", "prl-released-s2", "prl-quantile-s0", "prl-quantile-s1", "prl-quantile-s2"];
const EXPORT_CLAIMS = ["C3", "C5", "C12"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
let playback: Playback | undefined;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const armOf = (run: string) => run.replace(/-s\d$/, "");
const seedOf = (run: string) => Number(run.slice(-1));

function render(data: Data): void {
  const claims = new Map(data.claims.map((c) => [c.id, c]));
  // Copy may only quote a number that the cited claim lists in display_values; anything else stops the render.
  const num = (id: string, value: string): string => {
    if (!claims.get(id)?.display_values.includes(value)) throw new Error(`number ${value} is not in claim ${id}`);
    return value;
  };
  const claim = (id: string): string => {
    const c = claims.get(id);
    if (!c) throw new Error(`claim ${id} missing`);
    return `<p class="claim">${esc(c.text)} <span class="claim-id">Claim ${id}, ${esc(c.label)}</span></p>`;
  };
  const cases = data.groups.flatMap((g) => g.cases.map((c) => ({ ...c, group: g })));
  const example = cases.find((c) => c.mnist_test_index === data.example)!;

  const strip = (run: string, rec: RunRecord): string => {
    const arm = armOf(run);
    const cells = Array.from({ length: 100 }, (_, i) => {
      const x = i * 4 + Math.floor(i / 10) * 2;
      return `<rect x="${x}" y="4" width="3" height="20" class="${i < rec.correct_of_100 ? "on" : "off"}"/>`;
    }).join("");
    const lineX = data.pass_at * 4 + (data.pass_at / 10 - 1) * 2 + 0.5;
    const verdict = rec.counted ? "counted by ProbAcc(0.1)" : "not counted by ProbAcc(0.1)";
    const sentence = `${rec.correct_of_100} of 100 perturbed copies classified correctly, ${verdict}`;
    return `<div class="strip ${ARM_CLASS[arm]}">
      <p class="strip-name">${esc(ARM_NAME[arm])}, seed ${seedOf(run)}</p>
      <svg viewBox="0 0 418 28" role="img" aria-label="${esc(sentence)}" focusable="false" preserveAspectRatio="none">${cells}<line x1="${lineX}" y1="0" x2="${lineX}" y2="28" class="accept"/></svg>
      <p class="strip-verdict"><span class="count">${rec.correct_of_100} of 100</span> correct, ${verdict}. Clean image ${rec.clean_correct ? "classified correctly" : "misclassified"}.</p>
    </div>`;
  };

  const c = data.chart;
  const pos = (v: string) => `${((Number(v) - 50) / 40) * 100}%`;
  const chartRows = c.seeds.map((s, i) => `<div class="dot-row">
      <span class="dot-label">Seed ${s}</span>
      <span class="dot-track">
        <span class="pair-line" style="left:${pos(c.quantile[i])};right:calc(100% - ${pos(c.released[i])})"></span>
        ${s === 0 ? `<span class="mark mark-erm" style="left:${pos(c.erm_seed0)}" title="ERM ${c.erm_seed0}"></span>` : ""}
        <span class="mark mark-quantile" style="left:${pos(c.quantile[i])}" title="Exact quantile ${c.quantile[i]}"></span>
        <span class="mark mark-released" style="left:${pos(c.released[i])}" title="Released rule ${c.released[i]}"></span>
      </span>
    </div>`).join("");

  app.innerHTML = `
  <header class="first" aria-labelledby="title">
    <div class="lead">
      <p class="kicker">An independent study of Robey, Chamon, Pappas and Hassani, ICML 2022</p>
      <h1 id="title">Proba\u00ADbilis\u00ADtically robust learning, checked on ${num("C1", "2,000")} MNIST test images</h1>
      <p class="question">The paper trains a classifier to be right on most random perturbations of an input instead of on the single worst one. Does its ordering, PRL above ordinary training (ERM), still hold at small scale on a CPU, trained with the threshold rule from the released code?</p>
      <dl class="pair-list facts">
        <dt>In the paper, full MNIST, ${num("C11", "150")} epochs</dt>
        <dd>PRL ${num("C11", "99.27")}% and ERM ${num("C11", "97.96")}% of test images counted by ProbAcc(${num("C11", "0.1")})</dd>
        <dt>In our reproduction, ${num("C11", "4,000")} training images, ${num("C11", "63")} SGD steps</dt>
        <dd>PRL with the released threshold rule ${num("C5", "4.27")} points above ERM on ${num("C5", "2,000")} test images, ${num("C5", "95")}% interval ${num("C5", "2.68")} to ${num("C5", "5.88")}</dd>
      </dl>
      <p class="actions"><a class="button" href="#bench">Inspect a test image</a></p>
    </div>
    <figure class="sheet example" aria-labelledby="example-cap">
      <figcaption id="example-cap"><span class="fig-title">Saved example: MNIST test image <span class="mono">${example.mnist_test_index}</span></span> Our reproduction, seed ${num("C4", "0")}, the first cohort image that the released rule counts and ERM does not</figcaption>
      ${strip("erm-s0", example.runs["erm-s0"])}
      ${strip("prl-released-s0", example.runs["prl-released-s0"])}
      <p class="note">Each strip is ${num("C12", "100")} random perturbations of the image, drawn uniformly from the l-infinity ball of radius ${num("C12", "0.3")}. The rule at ${num("C12", "90")} is the acceptance line: ProbAcc(${num("C12", "0.1")}) counts the image when at least ${num("C12", "90")} copies are classified correctly. Filled cells give the count, not the order of the copies.</p>
    </figure>
  </header>

  <section class="band" aria-labelledby="paper">
    <h2 id="paper">In the paper: full MNIST, ${num("C11", "150")} epochs of Adadelta</h2>
    <div class="prose">
      <p>Adversarial training minimises the loss on the worst perturbation in a set, which the paper calls conservative because clean accuracy drops. Training on the average over random perturbations is the other end of the range. Probabilistically robust learning is in between: an input counts as an error only when more than a small fraction rho of its random perturbations are misclassified.</p>
      <p>Method in plain terms: for each training image the model draws M random perturbations and computes the loss on each. The training loss is CVaR, the tightest convex upper bound on that objective: each image gets a threshold alpha, and the model trains only on the part of each sampled loss above alpha. The paper's Algorithm 1 moves alpha by gradient steps alongside the weights.</p>
      <p>On MNIST the paper's Table 3 reports ProbAcc(${num("C11", "0.1")}) of ${num("C11", "99.27")}% for PRL and ${num("C11", "97.96")}% for ERM, and 10-step PGD accuracy of ${num("C10", "26.03")}% for PRL against ${num("C10", "0.01")}% for ERM.</p>
    </div>
  </section>

  <section class="band" aria-labelledby="repro">
    <h2 id="repro">Our reproduction: ${num("C11", "4,000")} training images, ${num("C11", "63")} SGD steps, ${num("C5", "2,000")} test images</h2>
    <div class="prose">
      <p>We trained PRL and ERM on a CPU with code that follows the released advbench code for the network, the perturbation sampler, the optimizer settings and the threshold rule, at a small fraction of the paper's training budget. Both were scored on the same held-out test images with the paper's ProbAcc definition.</p>
      ${claim("C5")}
      ${claim("C11")}
      ${claim("C10")}
    </div>
  </section>

  <section class="band" aria-labelledby="ext">
    <h2 id="ext">Our extension: exact 0.5 quantile threshold, same setup, seeds 0, 1 and 2</h2>
    <div class="prose">
      <h3>The setup difference: the released threshold rule</h3>
      ${claim("C7")}
      ${claim("C6")}
      <p>The extension keeps everything else fixed and sets alpha to the exact per-image 0.5 quantile of the ${num("C9", "10")} sampled losses, so each PRL seed is trained twice from the same weights and batch order, once per threshold rule.</p>
      <h3>Result on the same ${num("C1", "2,000")} test images</h3>
      ${claim("C1")}
      ${claim("C2")}
      ${claim("C4")}
      ${claim("C8")}
    </div>
    <figure class="sheet chart" aria-labelledby="chart-cap">
      <figcaption id="chart-cap"><span class="fig-title">ProbAcc(${num("C3", "0.1")}) per training seed, percent of ${num("C1", "2,000")} test images</span> Same setup for both PRL rules. ERM was trained with seed ${num("C4", "0")} only</figcaption>
      <ul class="legend" aria-label="Legend">
        <li><span class="key key-released" aria-hidden="true"></span>PRL, released threshold rule</li>
        <li><span class="key key-quantile" aria-hidden="true"></span>PRL, exact 0.5 quantile</li>
        <li><span class="key key-erm" aria-hidden="true"></span>ERM</li>
      </ul>
      <div class="dots" aria-hidden="true">${chartRows}
        <div class="dot-axis"><span>50%</span><span>70%</span><span>90%</span></div>
      </div>
      <div class="scroll-region" role="region" aria-label="ProbAcc(0.1) per seed as a table" tabindex="0">
        <table>
          <thead><tr><th scope="col">Seed</th><th scope="col">Released rule</th><th scope="col">Exact quantile</th><th scope="col">Quantile minus released</th><th scope="col">ERM</th></tr></thead>
          <tbody>${c.seeds.map((s, i) => `<tr><th scope="row">${s}</th><td>${num("C3", c.released[i])}</td><td>${num("C3", c.quantile[i])}</td><td>${num("C2", c.difference[i])}</td><td>${s === 0 ? num("C3", c.erm_seed0) : "not run"}</td></tr>`).join("")}
          <tr><th scope="row">Mean</th><td>${num("C3", c.released_mean)}</td><td>${num("C3", c.quantile_mean)}</td><td>-${num("C1", "18.02")}</td><td>${num("C3", c.erm_seed0)}</td></tr></tbody>
        </table>
      </div>
    </figure>
    <details>
      <summary>Extension details: an untested reason for the gap</summary>
      <div class="prose">${claim("C9")}</div>
    </details>
  </section>

  <section class="band bench" id="bench" aria-labelledby="bench-h">
    <h2 id="bench-h">Inspection bench: test images from our ${num("C1", "2,000")}-image cohort, all ${num("C14", "7")} trained models</h2>
    <p class="prose intro">Pick a test image, compare two trained models on its ${num("C12", "100")} perturbed copies and download the case record. The images are the first two in cohort order that meet each rule at seed ${num("C4", "0")}, the only seed with all three models. Each image appears once.</p>
    <div class="bench-grid">
      <form class="controls sheet" id="controls" aria-label="Bench controls">
        <fieldset class="picker">
          <legend>Test image</legend>
          ${data.groups.map((g) => `<div class="group"><p class="group-label" id="g-${g.id}">${esc(g.label)}</p>
            ${g.cases.length ? g.cases.map((k) => `<label class="pick" for="case-${k.mnist_test_index}"><input type="radio" name="image" id="case-${k.mnist_test_index}" value="${k.mnist_test_index}"><span>Test image <span class="mono">${k.mnist_test_index}</span></span></label>`).join("") : `<p class="muted">No image in the cohort meets this rule.</p>`}
          </div>`).join("")}
        </fieldset>
        <label class="field" for="compare">Compare with the released rule
          <select id="compare" name="compare">
            <option value="erm">ERM, seed 0 only</option>
            <option value="quantile">Exact 0.5 quantile, same seed</option>
          </select>
        </label>
        <fieldset class="seeds" id="seeds">
          <legend>Training seed</legend>
          ${[0, 1, 2].map((s) => `<label class="seed" for="seed-${s}"><input type="radio" name="seed" id="seed-${s}" value="${s}"><span>Seed ${s}</span></label>`).join("")}
          <p class="muted" id="seed-note"></p>
        </fieldset>
      </form>
      <div class="result">
        <div id="result" class="sheet" aria-live="polite"></div>
        <div class="bench-actions">
          <button type="button" class="button" id="export">Download case record</button>
          <button type="button" class="quiet" id="play" aria-describedby="playstate">Step through the images</button>
          <p class="muted" id="playstate" role="status">Playback is off</p>
          <p class="muted" id="export-status" role="status"></p>
        </div>
        <div class="scroll-region" role="region" aria-labelledby="evidence-h" tabindex="0">
          <h3 id="evidence-h">Evidence: every trained model on this image</h3>
          <table id="evidence"></table>
        </div>
      </div>
    </div>
  </section>

  <section class="band disclosures" aria-labelledby="more">
    <h2 id="more">Methods, checks and sources</h2>
    <details>
      <summary>Methods and limits of our runs</summary>
      <div class="prose">${claim("C12")}${claim("C16")}</div>
    </details>
    <details>
      <summary>Checks on our numbers</summary>
      <div class="prose">${claim("C13")}${claim("C14")}${claim("C15")}</div>
    </details>
    <details>
      <summary>Not run</summary>
      <div class="prose">${claim("C17")}</div>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <div class="prose">
        <p>Paper: Robey, Chamon, Pappas and Hassani, Probabilistically Robust Learning: Balancing Average- and Worst-case Performance, ICML 2022, <a href="https://arxiv.org/abs/2202.01136">arXiv 2202.01136</a> (version 3 read).</p>
        <p>Code: <a href="https://github.com/arobey1/advbench">advbench</a> at commit <span class="mono">bd2071d3ddf36775100819a99137a042da9e7d8e</span>, MIT license. Our training code follows it for the network, the perturbation sampler, the optimizer settings and the released threshold rule.</p>
        <p>Data: MNIST test images are named by index only. No images are shown or redistributed here, and the dataset license was not verified.</p>
        <p>Design review: Unslop by Damir Sokolovsky, CC BY 4.0.</p>
      </div>
    </details>
  </section>`;

  const resultEl = document.querySelector<HTMLElement>("#result")!;
  const evidence = document.querySelector<HTMLTableElement>("#evidence")!;
  const compare = document.querySelector<HTMLSelectElement>("#compare")!;
  const seedNote = document.querySelector<HTMLElement>("#seed-note")!;
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const exportStatus = document.querySelector<HTMLElement>("#export-status")!;

  const saved = readPrefs<Prefs>(PREFS_KEY, { compare: "erm", seed: 0, image: data.example });
  const state: Prefs = {
    compare: saved.compare === "quantile" ? "quantile" : "erm",
    seed: [0, 1, 2].includes(Number(saved.seed)) ? Number(saved.seed) : 0,
    image: cases.some((k) => k.mnist_test_index === Number(saved.image)) ? Number(saved.image) : data.example,
  };

  const runs = (): [string, string] => state.compare === "erm" ? ["prl-released-s0", "erm-s0"] : [`prl-released-s${state.seed}`, `prl-quantile-s${state.seed}`];

  function update(): void {
    const k = cases.find((x) => x.mnist_test_index === state.image)!;
    if (state.compare === "erm") state.seed = 0;
    compare.value = state.compare;
    document.querySelectorAll<HTMLInputElement>("input[name=image]").forEach((i) => { i.checked = Number(i.value) === state.image; });
    document.querySelectorAll<HTMLInputElement>("input[name=seed]").forEach((i) => {
      i.checked = Number(i.value) === state.seed;
      i.disabled = state.compare === "erm" && i.value !== "0";
    });
    seedNote.textContent = state.compare === "erm" ? "ERM was trained with seed 0 only, so this comparison uses seed 0." : "";
    const [a, b] = runs();
    resultEl.innerHTML = `<h3 class="result-title">Test image <span class="mono">${k.mnist_test_index}</span>, seed ${state.seed}</h3>
      <p class="muted">Group at seed 0: ${esc(k.group.label)}</p>
      ${strip(a, k.runs[a])}${strip(b, k.runs[b])}`;
    evidence.innerHTML = `<thead><tr><th scope="col">Trained model</th><th scope="col">Seed</th><th scope="col">Correct of 100</th><th scope="col">Counted by ProbAcc(0.1)</th><th scope="col">Clean image</th><th scope="col">Source</th></tr></thead>
      <tbody>${RUN_ORDER.map((r) => { const v = k.runs[r]; return `<tr${r === a || r === b ? ' class="shown"' : ""}><th scope="row">${esc(ARM_NAME[armOf(r)])}</th><td>${seedOf(r)}</td><td class="num">${v.correct_of_100}</td><td>${v.counted ? "yes" : "no"}</td><td>${v.clean_correct ? "correct" : "wrong"}</td><td class="mono src">${esc(v.source)}</td></tr>`; }).join("")}</tbody>`;
    writePrefs(PREFS_KEY, state);
  }

  document.querySelector("#controls")!.addEventListener("change", (e) => {
    const t = e.target as HTMLInputElement | HTMLSelectElement;
    if (t.name === "image") state.image = Number(t.value);
    if (t.name === "seed") state.seed = Number(t.value);
    if (t.name === "compare") state.compare = t.value === "quantile" ? "quantile" : "erm";
    update();
  });
  document.querySelector("#controls")!.addEventListener("submit", (e) => e.preventDefault());

  document.querySelector("#export")!.addEventListener("click", () => {
    const k = cases.find((x) => x.mnist_test_index === state.image)!;
    const [a, b] = runs();
    const file = `study-115-test-image-${k.mnist_test_index}.json`;
    downloadJson(file, { case: { mnist_test_index: k.mnist_test_index, cohort_position: k.pos, group: k.group.id, runs: k.runs }, comparison: { shown: [a, b], seed: state.seed }, pass_at: data.pass_at }, data, EXPORT_CLAIMS);
    exportStatus.textContent = `Downloaded ${file}`;
  });

  const order = cases.map((k) => k.mnist_test_index);
  playback = new Playback(order.length, 1400, (i) => { state.image = order[i]; update(); }, (s) => {
    playState.textContent = s === "playing" ? "Playback is playing" : s === "paused" ? "Playback is paused" : "Playback is done";
    playBtn.textContent = s === "playing" ? "Pause" : "Step through the images";
  });
  playBtn.addEventListener("click", () => {
    if (playBtn.textContent === "Pause") playback!.pause();
    else { if (order.indexOf(state.image) === order.length - 1) playback!.reset(); playback!.play(); }
  });
  const applyMotion = () => {
    playBtn.hidden = reducedMotion.matches;
    if (reducedMotion.matches) { playback?.pause(); playState.textContent = "Playback is off under reduced motion. The evidence table lists every model"; }
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.groups) || !data.chart) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = `Saved results loaded from data.json, sha256 ${data.data_sha256.slice(0, 12)}`;
  } catch {
    app.hidden = true;
    app.innerHTML = "";
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
