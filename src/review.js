(() => {
  const el = id => document.getElementById(id);
  const passages = [...document.querySelectorAll("[data-accession] li")].map(item => {
    const filing = item.closest("[data-accession]");
    const text = item.querySelector("span").textContent;
    return { id: filing.dataset.accession + ":" + item.dataset.index, text,
      ticker: filing.dataset.ticker, url: filing.querySelector("a").href,
      flagged: item.dataset.flagged === "1",
      words: [...new Set(text.toLowerCase().match(/[a-z]{3,}/g) || [])] };
  });
  const key = "sec-ai-deployment-review-v1";
  let labels = {};
  try { labels = JSON.parse(localStorage.getItem(key) || "{}") || {}; } catch {}
  const skipped = new Set();
  let current;
  for (const ticker of [...new Set(passages.map(p => p.ticker))].sort()) {
    el("review-ticker").add(new Option(ticker, ticker));
  }
  function show() {
    const counts = [new Map(), new Map()];
    const sizes = [0, 0];
    for (const passage of passages) {
      const label = labels[passage.id];
      if (label !== 0 && label !== 1) continue;
      sizes[label]++;
      for (const word of passage.words) {
        counts[label].set(word, (counts[label].get(word) || 0) + 1);
      }
    }
    const trained = sizes.every(n => n > 0);
    // Smoothed word likelihood ratios. Average by length for comparable ranking.
    const score = p => p.words.reduce((sum, word) => {
      if (!counts.some(group => group.has(word))) return sum;
      const rate = i => ((counts[i].get(word) || 0) + 1) / (sizes[i] + 2);
      return sum + Math.log(rate(1) / rate(0));
    }, 0) / Math.max(p.words.length, 1);
    const candidates = passages.filter(p => p.ticker === el("review-ticker").value &&
      !Object.hasOwn(labels, p.id) && !skipped.has(p.id));
    candidates.sort((a, b) => trained ? score(b) - score(a) : Number(b.flagged) - Number(a.flagged));
    current = candidates[0];
    el("review-status").textContent = `${sizes[1]} deployment labels, ${sizes[0]} other labels. ` +
      (trained ? "Ranked by your labels." : "Mark one passage of each kind to train the ranking.");
    el("review-text").textContent = current?.text || "No more passages in this queue. Choose another company or revisit skipped passages.";
    el("review-source").hidden = !current;
    if (current) el("review-source").href = current.url;
    for (const id of ["review-yes", "review-no", "review-skip"]) el(id).disabled = !current;
    el("review-export").disabled = !sizes.some(Boolean);
  }
  function label(value) {
    if (!current) return;
    labels[current.id] = value;
    try { localStorage.setItem(key, JSON.stringify(labels)); }
    catch { el("review-storage").textContent = "This browser blocked local saving. Export before closing."; }
    show();
  }
  el("review-yes").onclick = () => label(1);
  el("review-no").onclick = () => label(0);
  el("review-skip").onclick = () => { if (current) skipped.add(current.id); show(); };
  el("review-revisit").onclick = () => { skipped.clear(); show(); };
  el("review-ticker").onchange = show;
  el("review-export").onclick = () => {
    const records = passages.filter(p => Object.hasOwn(labels, p.id)).map(p => ({
      id: p.id, ticker: p.ticker, sec_url: p.url, passage: p.text,
      label: labels[p.id] === 1 ? "company_reported_deployment" : "other"
    }));
    const url = URL.createObjectURL(new Blob([JSON.stringify(records, null, 2)], { type: "application/json" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "ai-deployment-review.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  el("review-ticker").value = "MSFT";
  show();
})();
