/* repli-qa v2: Waiting Loop -> Exact YouTube start_s..end_s Embed (Decision, not Generate) */

function showWaiting() {
  document.getElementById("stage-badge").textContent = "BEKLEME DÖNGÜSÜ · SEÇİLİYOR";
  document.getElementById("stage-range").textContent = "Arşiv taranıyor...";
  document.getElementById("waiting-box").style.display = "block";
  document.getElementById("video-wrap").style.display = "none";
  document.getElementById("clip-meta").style.display = "none";
}

function renderClip(decision, clip) {
  const dur = clip.end_s - clip.start_s;
  document.getElementById("stage-badge").textContent = decision.fallback
    ? "GÜVENLİ FALLBACK KLİBİ"
    : "KATALOGDAN SEÇİLDİ (ÜRETİM YOK)";
  document.getElementById("stage-range").textContent = `${clip.start_s}s – ${clip.end_s}s (${dur} sn)`;

  document.getElementById("waiting-box").style.display = "none";
  document.getElementById("video-wrap").style.display = "block";
  document.getElementById("clip-meta").style.display = "block";

  const embedUrl = `https://www.youtube.com/embed/${clip.youtube_id}?start=${clip.start_s}&end=${clip.end_s}&autoplay=1&rel=0`;
  document.getElementById("yt-iframe").src = embedUrl;

  document.getElementById("clip-title").textContent = clip.title;
  document.getElementById("clip-transcript").textContent = clip.transcript;
  document.getElementById("clip-source").href = `${clip.source_url}&t=${clip.start_s}s`;
  document.getElementById("clip-layer").textContent = `katman: ${decision.layer}`;
  document.getElementById("clip-latency").textContent = `${decision.latency_ms} ms`;

  document.getElementById("k-clip").textContent = decision.clip_id;
  document.getElementById("k-layer").textContent = decision.layer;
  document.getElementById("k-ms").textContent = `${decision.latency_ms} ms`;
  document.getElementById("reason-box").textContent = `${decision.reason} (güven: ${Math.round(decision.confidence * 100)}%)`;
  document.getElementById("json-out").textContent = JSON.stringify(decision, null, 2);

  document.querySelectorAll(".cat-tag").forEach((el) => {
    el.classList.toggle("active", el.getAttribute("data-id") === decision.clip_id);
  });
}

async function ask(query) {
  showWaiting();
  await new Promise((r) => setTimeout(r, 300));
  const res = await fetch("/api/decide", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });
  const data = await res.json();
  renderClip(data.decision, data.clip);
}

window.quickAsk = function (text) {
  document.getElementById("query-input").value = text;
  ask(text);
};

document.getElementById("ask-form").addEventListener("submit", (e) => {
  e.preventDefault();
  ask(document.getElementById("query-input").value);
});

(async function initCatalog() {
  const res = await fetch("/catalog.json");
  const data = await res.json();
  const list = document.getElementById("catalog-list");
  list.innerHTML = "";
  data.clips.forEach((c) => {
    const span = document.createElement("span");
    span.className = "cat-tag";
    span.setAttribute("data-id", c.clip_id);
    span.textContent = `${c.clip_id} (${c.end_s - c.start_s}s)`;
    list.appendChild(span);
  });
})();
