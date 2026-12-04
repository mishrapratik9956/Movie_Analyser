const $ = (id) => document.getElementById(id);
const grid = $("grid"), q = $("q"), form = $("search"), sheet = $("sheet"), body = $("dossier-body");
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
let voiceMode = false, lastFocus = null;

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}
async function api(url, opts) {
  const res = await fetch(url, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Something went wrong.");
  return data;
}

/* ---------- Spotlight ---------- */
addEventListener("pointermove", (e) => {
  document.documentElement.style.setProperty("--mx", e.clientX + "px");
  document.documentElement.style.setProperty("--my", e.clientY + "px");
});

/* ---------- Voice ---------- */
const synth = window.speechSynthesis;
function speak(text, onend) {
  if (!synth) return;
  synth.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.onend = u.onerror = () => onend && onend();
  synth.speak(u);
}
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
if (SR) {
  const mic = $("mic"), rec = new SR();
  mic.hidden = false;
  rec.lang = navigator.language || "en-US";
  rec.interimResults = true;
  rec.onresult = (e) => {
    q.value = [...e.results].map((r) => r[0].transcript).join("");
    if (e.results[e.results.length - 1].isFinal) { voiceMode = true; form.requestSubmit(); }
  };
  rec.onend = rec.onerror = () => mic.classList.remove("live");
  mic.addEventListener("click", () => {
    if (mic.classList.contains("live")) return rec.stop();
    synth?.cancel();
    try { rec.start(); mic.classList.add("live"); } catch { /* already listening */ }
  });
}

/* ---------- Shelf ---------- */
function card(m, i) {
  const b = el("button", "card"); b.style.setProperty("--i", i);
  const p = el("span", "poster");
  if (m.poster) { const img = el("img"); img.src = m.poster; img.alt = ""; img.loading = "lazy"; p.append(img); }
  else p.append(el("span", "ph", m.title));
  if (m.rating) p.append(el("span", "badge", "★ " + m.rating));
  b.append(p, el("span", "name", m.title), el("span", "yr", m.year ?? ""));
  b.addEventListener("click", () => openDossier(m));
  if (!reduceMotion) {
    b.addEventListener("pointermove", (e) => {
      const r = b.getBoundingClientRect();
      p.style.setProperty("--ry", ((e.clientX - r.left) / r.width - .5) * 16 + "deg");
      p.style.setProperty("--rx", (.5 - (e.clientY - r.top) / r.height) * 16 + "deg");
    });
    b.addEventListener("pointerleave", () => { p.style.setProperty("--rx", "0deg"); p.style.setProperty("--ry", "0deg"); });
  }
  return b;
}
function showShelf(title, items, emptyMsg) {
  $("shelf-title").textContent = title;
  grid.replaceChildren(...(items.length ? items.map(card) : [el("p", "note", emptyMsg)]));
}
async function loadTrending() {
  try { showShelf("Popular picks", (await api("/api/trending")).results, "Nothing to show right now."); }
  catch (err) { grid.replaceChildren(el("p", "note", err.message)); }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = q.value.trim();
  if (!text) return;
  if (!voiceMode) synth?.cancel();
  grid.replaceChildren(el("p", "note", "Searching…"));
  try {
    const { results } = await api("/api/search?q=" + encodeURIComponent(text));
    showShelf(`Results for “${text}”`, results, "No movies found. Try “Analyze my text” to describe the plot instead.");
    if (voiceMode) speak(results.length ? `I found ${results.length} movies for ${text}. Tap one and I'll tell you what I think.` : `I couldn't find anything for ${text}.`);
  } catch (err) { grid.replaceChildren(el("p", "note", err.message)); }
  voiceMode = false;
});
$("describe").addEventListener("click", () => {
  const text = q.value.trim();
  if (text.length < 3) { q.focus(); q.placeholder = "Type or speak a plot description first…"; return; }
  openDossier(null, text);
});

/* ---------- Dossier ---------- */
function chips(list, cls = "") { const w = el("div", "chips"); list.forEach((x) => w.append(el("span", "chip " + cls, x))); return w; }
function bullets(title, list) { const d = el("div"); d.append(el("div", "label", title)); const u = el("ul"); list.forEach((x) => u.append(el("li", "", x))); d.append(u); return d; }

function renderAnalysis(a, m) {
  const head = el("div", "d-head"), info = el("div");
  info.append(el("h3", "", a.title + (a.release_year ? ` (${a.release_year})` : "")), chips(a.genre, "g"));
  const ring = el("div", "ring");
  ring.innerHTML = '<svg width="104" height="104" viewBox="0 0 104 104"><circle class="bg" cx="52" cy="52" r="44" fill="none" stroke-width="7"/><circle class="fg" cx="52" cy="52" r="44" fill="none" stroke-width="7"/></svg>';
  ring.append(el("b", "", a.rating.toFixed(1)), el("small", "", "AI estimate"));
  head.append(ring, info);

  const meta = el("p", "meta");
  if (a.director) { meta.append(el("b", "", "Directed by "), document.createTextNode(a.director + ". ")); }
  if (a.cast.length) { meta.append(el("b", "", "Starring "), document.createTextNode(a.cast.join(", ") + ".")); }

  const cols = el("div", "cols"); cols.append(bullets("What works", a.strengths), bullets("What doesn't", a.weaknesses));
  const read = el("button", "action", "Read aloud"); read.type = "button";
  const text = `${a.title}. I'd rate it ${a.rating.toFixed(1)} out of 10. ${a.summary} ${a.verdict}`;
  const toggle = () => {
    if (read.classList.contains("on")) { synth.cancel(); read.classList.remove("on"); read.textContent = "Read aloud"; }
    else { read.classList.add("on"); read.textContent = "Stop"; speak(text, () => { read.classList.remove("on"); read.textContent = "Read aloud"; }); }
  };
  read.addEventListener("click", toggle);
  if (!synth) read.hidden = true;

  body.replaceChildren(head, meta, el("div", "label", "The story"), el("p", "", a.summary),
    ...(a.characters.length ? [el("div", "label", "Key characters"), chips(a.characters)] : []),
    cols, el("blockquote", "verdict", a.verdict), read);
  requestAnimationFrame(() => requestAnimationFrame(() => { ring.querySelector(".fg").style.strokeDashoffset = 276.5 * (1 - a.rating / 10); }));
  if (voiceMode) { voiceMode = false; toggle(); }
}

async function openDossier(m, description) {
  lastFocus = document.activeElement;
  synth?.cancel();
  body.replaceChildren(el("div", "label", "Reading the reel…"), ...Array.from({ length: 7 }, () => el("div", "skeleton")));
  sheet.classList.add("open"); sheet.setAttribute("aria-hidden", "false"); $("close").focus();
  const prompt = description ?? `${m.title}${m.year ? ` (${m.year})` : ""}. ${m.overview}`;
  try {
    renderAnalysis(await api("/api/analyze", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ description: prompt }) }), m);
  } catch (err) { body.replaceChildren(el("p", "note", err.message)); }
}
function closeDossier() {
  synth?.cancel(); sheet.classList.remove("open"); sheet.setAttribute("aria-hidden", "true"); lastFocus?.focus();
}
$("close").addEventListener("click", closeDossier);
$("scrim").addEventListener("click", closeDossier);
addEventListener("keydown", (e) => { if (e.key === "Escape" && sheet.classList.contains("open")) closeDossier(); });

loadTrending();