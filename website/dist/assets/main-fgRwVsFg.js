(function(){const r=document.createElement("link").relList;if(r&&r.supports&&r.supports("modulepreload"))return;for(const o of document.querySelectorAll('link[rel="modulepreload"]'))n(o);new MutationObserver(o=>{for(const c of o)if(c.type==="childList")for(const p of c.addedNodes)p.tagName==="LINK"&&p.rel==="modulepreload"&&n(p)}).observe(document,{childList:!0,subtree:!0});function t(o){const c={};return o.integrity&&(c.integrity=o.integrity),o.referrerPolicy&&(c.referrerPolicy=o.referrerPolicy),o.crossOrigin==="use-credentials"?c.credentials="include":o.crossOrigin==="anonymous"?c.credentials="omit":c.credentials="same-origin",c}function n(o){if(o.ep)return;o.ep=!0;const c=t(o);fetch(o.href,c)}})();async function H(){const a=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!a.ok)throw new Error(`HTTP ${a.status}`);const r=await a.json();if(r.schema!==1||!Array.isArray(r.claims))throw new Error("unexpected data shape");return r}function G(a,r,t,n){const o={schema:1,package_version:t.package_version,data_sha256:t.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...r},c=new Blob([JSON.stringify(o,null,1)],{type:"application/json"}),p=document.createElement("a");p.href=URL.createObjectURL(c),p.download=a,p.click(),URL.revokeObjectURL(p.href)}const w=window.matchMedia("(prefers-reduced-motion: reduce)");class J{constructor(r,t,n,o){this.steps=r,this.intervalMs=t,this.onStep=n,this.onState=o,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(w.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(r){this.step=Math.max(0,Math.min(r,this.steps-1)),this.onStep(this.step)}stop(r){window.clearInterval(this.timer),this.timer=void 0,this.onState(r)}}function F(a,r){try{const t=localStorage.getItem(a);if(!t)return r;const n=JSON.parse(t);return typeof n=="object"&&n!==null?{...r,...n}:r}catch{return r}}function X(a,r){try{localStorage.setItem(a,JSON.stringify(r))}catch{}}const q="study-115-bench",E={erm:"ERM","prl-released":"PRL, released threshold rule","prl-quantile":"PRL, exact 0.5 quantile threshold"},z={erm:"arm-erm","prl-released":"arm-released","prl-quantile":"arm-quantile"},K=["erm-s0","prl-released-s0","prl-released-s1","prl-released-s2","prl-quantile-s0","prl-quantile-s1","prl-quantile-s2"],W=["C3","C5","C12"],f=document.querySelector("#status"),L=document.querySelector("#error"),$=document.querySelector("#app");let y;const m=a=>a.replace(/[&<>"]/g,r=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[r]),k=a=>a.replace(/-s\d$/,""),A=a=>Number(a.slice(-1));function Y(a){const r=new Map(a.claims.map(e=>[e.id,e])),t=(e,s)=>{if(!r.get(e)?.display_values.includes(s))throw new Error(`number ${s} is not in claim ${e}`);return s},n=e=>{const s=r.get(e);if(!s)throw new Error(`claim ${e} missing`);return`<p class="claim">${m(s.text)} <span class="claim-id">Claim ${e}, ${m(s.label)}</span></p>`},o=a.groups.flatMap(e=>e.cases.map(s=>({...s,group:e}))),c=o.find(e=>e.mnist_test_index===a.example),p=(e,s)=>{const h=k(e),l=Array.from({length:100},(Q,_)=>`<rect x="${_*4+Math.floor(_/10)*2}" y="4" width="3" height="20" class="${_<s.correct_of_100?"on":"off"}"/>`).join(""),u=a.pass_at*4+(a.pass_at/10-1)*2+.5,R=s.counted?"counted by ProbAcc(0.1)":"not counted by ProbAcc(0.1)",B=`${s.correct_of_100} of 100 perturbed copies classified correctly, ${R}`;return`<div class="strip ${z[h]}">
      <p class="strip-name">${m(E[h])}, seed ${A(e)}</p>
      <svg viewBox="0 0 418 28" role="img" aria-label="${m(B)}" focusable="false" preserveAspectRatio="none">${l}<line x1="${u}" y1="0" x2="${u}" y2="28" class="accept"/></svg>
      <p class="strip-verdict"><span class="count">${s.correct_of_100} of 100</span> correct, ${R}. Clean image ${s.clean_correct?"classified correctly":"misclassified"}.</p>
    </div>`},d=a.chart,b=e=>`${(Number(e)-50)/40*100}%`,N=d.seeds.map((e,s)=>`<div class="dot-row">
      <span class="dot-label">Seed ${e}</span>
      <span class="dot-track">
        <span class="pair-line" style="left:${b(d.quantile[s])};right:calc(100% - ${b(d.released[s])})"></span>
        ${e===0?`<span class="mark mark-erm" style="left:${b(d.erm_seed0)}" title="ERM ${d.erm_seed0}"></span>`:""}
        <span class="mark mark-quantile" style="left:${b(d.quantile[s])}" title="Exact quantile ${d.quantile[s]}"></span>
        <span class="mark mark-released" style="left:${b(d.released[s])}" title="Released rule ${d.released[s]}"></span>
      </span>
    </div>`).join("");$.innerHTML=`
  <header class="first" aria-labelledby="title">
    <div class="lead">
      <p class="kicker">An independent study of Robey, Chamon, Pappas and Hassani, ICML 2022</p>
      <h1 id="title">Proba­bilis­tically robust learning, checked on ${t("C1","2,000")} MNIST test images</h1>
      <p class="question">The paper trains a classifier to be right on most random perturbations of an input instead of on the single worst one. Does its ordering, PRL above ordinary training (ERM), still hold at small scale on a CPU, trained with the threshold rule from the released code?</p>
      <dl class="pair-list facts">
        <dt>In the paper, full MNIST, ${t("C11","150")} epochs</dt>
        <dd>PRL ${t("C11","99.27")}% and ERM ${t("C11","97.96")}% of test images counted by ProbAcc(${t("C11","0.1")})</dd>
        <dt>In our reproduction, ${t("C11","4,000")} training images, ${t("C11","63")} SGD steps</dt>
        <dd>PRL with the released threshold rule ${t("C5","4.27")} points above ERM on ${t("C5","2,000")} test images, ${t("C5","95")}% interval ${t("C5","2.68")} to ${t("C5","5.88")}</dd>
      </dl>
      <p class="actions"><a class="button" href="#bench">Inspect a test image</a></p>
    </div>
    <figure class="sheet example" aria-labelledby="example-cap">
      <figcaption id="example-cap"><span class="fig-title">Saved example: MNIST test image <span class="mono">${c.mnist_test_index}</span></span> Our reproduction, seed ${t("C4","0")}, the first cohort image that the released rule counts and ERM does not</figcaption>
      ${p("erm-s0",c.runs["erm-s0"])}
      ${p("prl-released-s0",c.runs["prl-released-s0"])}
      <p class="note">Each strip is ${t("C12","100")} random perturbations of the image, drawn uniformly from the l-infinity ball of radius ${t("C12","0.3")}. The rule at ${t("C12","90")} is the acceptance line: ProbAcc(${t("C12","0.1")}) counts the image when at least ${t("C12","90")} copies are classified correctly. Filled cells give the count, not the order of the copies.</p>
    </figure>
  </header>

  <section class="band" aria-labelledby="paper">
    <h2 id="paper">In the paper: full MNIST, ${t("C11","150")} epochs of Adadelta</h2>
    <div class="prose">
      <p>Adversarial training minimises the loss on the worst perturbation in a set, which the paper calls conservative because clean accuracy drops. Training on the average over random perturbations is the other end of the range. Probabilistically robust learning is in between: an input counts as an error only when more than a small fraction rho of its random perturbations are misclassified.</p>
      <p>Method in plain terms: for each training image the model draws M random perturbations and computes the loss on each. The training loss is CVaR, the tightest convex upper bound on that objective: each image gets a threshold alpha, and the model trains only on the part of each sampled loss above alpha. The paper's Algorithm 1 moves alpha by gradient steps alongside the weights.</p>
      <p>On MNIST the paper's Table 3 reports ProbAcc(${t("C11","0.1")}) of ${t("C11","99.27")}% for PRL and ${t("C11","97.96")}% for ERM, and 10-step PGD accuracy of ${t("C10","26.03")}% for PRL against ${t("C10","0.01")}% for ERM.</p>
    </div>
  </section>

  <section class="band" aria-labelledby="repro">
    <h2 id="repro">Our reproduction: ${t("C11","4,000")} training images, ${t("C11","63")} SGD steps, ${t("C5","2,000")} test images</h2>
    <div class="prose">
      <p>We trained PRL and ERM on a CPU with code that follows the released advbench code for the network, the perturbation sampler, the optimizer settings and the threshold rule, at a small fraction of the paper's training budget. Both were scored on the same held-out test images with the paper's ProbAcc definition.</p>
      ${n("C5")}
      ${n("C11")}
      ${n("C10")}
    </div>
  </section>

  <section class="band" aria-labelledby="ext">
    <h2 id="ext">Our extension: exact 0.5 quantile threshold, same setup, seeds 0, 1 and 2</h2>
    <div class="prose">
      <h3>The setup difference: the released threshold rule</h3>
      ${n("C7")}
      ${n("C6")}
      <p>The extension keeps everything else fixed and sets alpha to the exact per-image 0.5 quantile of the ${t("C9","10")} sampled losses, so each PRL seed is trained twice from the same weights and batch order, once per threshold rule.</p>
      <h3>Result on the same ${t("C1","2,000")} test images</h3>
      ${n("C1")}
      ${n("C2")}
      ${n("C4")}
      ${n("C8")}
    </div>
    <figure class="sheet chart" aria-labelledby="chart-cap">
      <figcaption id="chart-cap"><span class="fig-title">ProbAcc(${t("C3","0.1")}) per training seed, percent of ${t("C1","2,000")} test images</span> Same setup for both PRL rules. ERM was trained with seed ${t("C4","0")} only</figcaption>
      <ul class="legend" aria-label="Legend">
        <li><span class="key key-released" aria-hidden="true"></span>PRL, released threshold rule</li>
        <li><span class="key key-quantile" aria-hidden="true"></span>PRL, exact 0.5 quantile</li>
        <li><span class="key key-erm" aria-hidden="true"></span>ERM</li>
      </ul>
      <div class="dots" aria-hidden="true">${N}
        <div class="dot-axis"><span>50%</span><span>70%</span><span>90%</span></div>
      </div>
      <div class="scroll-region" role="region" aria-label="ProbAcc(0.1) per seed as a table" tabindex="0">
        <table>
          <thead><tr><th scope="col">Seed</th><th scope="col">Released rule</th><th scope="col">Exact quantile</th><th scope="col">Quantile minus released</th><th scope="col">ERM</th></tr></thead>
          <tbody>${d.seeds.map((e,s)=>`<tr><th scope="row">${e}</th><td>${t("C3",d.released[s])}</td><td>${t("C3",d.quantile[s])}</td><td>${t("C2",d.difference[s])}</td><td>${e===0?t("C3",d.erm_seed0):"not run"}</td></tr>`).join("")}
          <tr><th scope="row">Mean</th><td>${t("C3",d.released_mean)}</td><td>${t("C3",d.quantile_mean)}</td><td>-${t("C1","18.02")}</td><td>${t("C3",d.erm_seed0)}</td></tr></tbody>
        </table>
      </div>
    </figure>
    <details>
      <summary>Extension details: an untested reason for the gap</summary>
      <div class="prose">${n("C9")}</div>
    </details>
  </section>

  <section class="band bench" id="bench" aria-labelledby="bench-h">
    <h2 id="bench-h">Inspection bench: test images from our ${t("C1","2,000")}-image cohort, all ${t("C14","7")} trained models</h2>
    <p class="prose intro">Pick a test image, compare two trained models on its ${t("C12","100")} perturbed copies and download the case record. The images are the first two in cohort order that meet each rule at seed ${t("C4","0")}, the only seed with all three models. Each image appears once.</p>
    <div class="bench-grid">
      <form class="controls sheet" id="controls" aria-label="Bench controls">
        <fieldset class="picker">
          <legend>Test image</legend>
          ${a.groups.map(e=>`<div class="group"><p class="group-label" id="g-${e.id}">${m(e.label)}</p>
            ${e.cases.length?e.cases.map(s=>`<label class="pick" for="case-${s.mnist_test_index}"><input type="radio" name="image" id="case-${s.mnist_test_index}" value="${s.mnist_test_index}"><span>Test image <span class="mono">${s.mnist_test_index}</span></span></label>`).join(""):'<p class="muted">No image in the cohort meets this rule.</p>'}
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
          ${[0,1,2].map(e=>`<label class="seed" for="seed-${e}"><input type="radio" name="seed" id="seed-${e}" value="${e}"><span>Seed ${e}</span></label>`).join("")}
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
      <div class="prose">${n("C12")}${n("C16")}</div>
    </details>
    <details>
      <summary>Checks on our numbers</summary>
      <div class="prose">${n("C13")}${n("C14")}${n("C15")}</div>
    </details>
    <details>
      <summary>Not run</summary>
      <div class="prose">${n("C17")}</div>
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
  </section>`;const I=document.querySelector("#result"),O=document.querySelector("#evidence"),j=document.querySelector("#compare"),D=document.querySelector("#seed-note"),v=document.querySelector("#play"),S=document.querySelector("#playstate"),U=document.querySelector("#export-status"),g=F(q,{compare:"erm",seed:0,image:a.example}),i={compare:g.compare==="quantile"?"quantile":"erm",seed:[0,1,2].includes(Number(g.seed))?Number(g.seed):0,image:o.some(e=>e.mnist_test_index===Number(g.image))?Number(g.image):a.example},P=()=>i.compare==="erm"?["prl-released-s0","erm-s0"]:[`prl-released-s${i.seed}`,`prl-quantile-s${i.seed}`];function x(){const e=o.find(l=>l.mnist_test_index===i.image);i.compare==="erm"&&(i.seed=0),j.value=i.compare,document.querySelectorAll("input[name=image]").forEach(l=>{l.checked=Number(l.value)===i.image}),document.querySelectorAll("input[name=seed]").forEach(l=>{l.checked=Number(l.value)===i.seed,l.disabled=i.compare==="erm"&&l.value!=="0"}),D.textContent=i.compare==="erm"?"ERM was trained with seed 0 only, so this comparison uses seed 0.":"";const[s,h]=P();I.innerHTML=`<h3 class="result-title">Test image <span class="mono">${e.mnist_test_index}</span>, seed ${i.seed}</h3>
      <p class="muted">Group at seed 0: ${m(e.group.label)}</p>
      ${p(s,e.runs[s])}${p(h,e.runs[h])}`,O.innerHTML=`<thead><tr><th scope="col">Trained model</th><th scope="col">Seed</th><th scope="col">Correct of 100</th><th scope="col">Counted by ProbAcc(0.1)</th><th scope="col">Clean image</th><th scope="col">Source</th></tr></thead>
      <tbody>${K.map(l=>{const u=e.runs[l];return`<tr${l===s||l===h?' class="shown"':""}><th scope="row">${m(E[k(l)])}</th><td>${A(l)}</td><td class="num">${u.correct_of_100}</td><td>${u.counted?"yes":"no"}</td><td>${u.clean_correct?"correct":"wrong"}</td><td class="mono src">${m(u.source)}</td></tr>`}).join("")}</tbody>`,X(q,i)}document.querySelector("#controls").addEventListener("change",e=>{const s=e.target;s.name==="image"&&(i.image=Number(s.value)),s.name==="seed"&&(i.seed=Number(s.value)),s.name==="compare"&&(i.compare=s.value==="quantile"?"quantile":"erm"),x()}),document.querySelector("#controls").addEventListener("submit",e=>e.preventDefault()),document.querySelector("#export").addEventListener("click",()=>{const e=o.find(u=>u.mnist_test_index===i.image),[s,h]=P(),l=`study-115-test-image-${e.mnist_test_index}.json`;G(l,{case:{mnist_test_index:e.mnist_test_index,cohort_position:e.pos,group:e.group.id,runs:e.runs},comparison:{shown:[s,h],seed:i.seed},pass_at:a.pass_at},a,W),U.textContent=`Downloaded ${l}`});const C=o.map(e=>e.mnist_test_index);y=new J(C.length,1400,e=>{i.image=C[e],x()},e=>{S.textContent=e==="playing"?"Playback is playing":e==="paused"?"Playback is paused":"Playback is done",v.textContent=e==="playing"?"Pause":"Step through the images"}),v.addEventListener("click",()=>{v.textContent==="Pause"?y.pause():(C.indexOf(i.image)===C.length-1&&y.reset(),y.play())});const M=()=>{v.hidden=w.matches,w.matches&&(y?.pause(),S.textContent="Playback is off under reduced motion. The evidence table lists every model")};w.addEventListener("change",M),M(),x()}async function T(){f.setAttribute("aria-busy","true"),f.textContent="Loading saved results",L.hidden=!0;try{const a=await H();if(!Array.isArray(a.groups)||!a.chart)throw new Error("unexpected data shape");Y(a),$.hidden=!1,$.setAttribute("data-ready",""),f.setAttribute("aria-busy","false"),f.textContent=`Saved results loaded from data.json, sha256 ${a.data_sha256.slice(0,12)}`}catch{$.hidden=!0,$.innerHTML="",f.setAttribute("aria-busy","false"),f.textContent="",L.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{T()});T();
