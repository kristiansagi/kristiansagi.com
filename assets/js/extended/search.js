// apple.com-style search: see layouts/_partials/search.html
(() => {
  const root = document.documentElement;
  const toggle = document.getElementById("search-toggle");
  const panel = document.getElementById("search-panel");
  if (!toggle || !panel) return;

  const input = panel.querySelector("#search-input");
  const clear = panel.querySelector(".search-clear");
  const heading = panel.querySelector("#search-heading");
  const quickLinks = panel.querySelector("#search-quicklinks");
  const results = panel.querySelector("#search-results");
  const MAX_RESULTS = 6;

  // Lower case without accents, one character for one, so positions still match the original text
  const fold = (text) =>
    text.replace(/[^\x00-\x7f]/g, (c) => c.normalize("NFD")[0]).replace(/[’‘]/g, "'").toLowerCase();

  let pages; // promise, so the index is fetched once and only when search is used
  const loadPages = () => {
    pages ??= fetch(panel.dataset.index)
      .then((r) => {
        if (!r.ok) throw new Error(`search index: ${r.status}`);
        return r.json();
      })
      .then((list) =>
        list.map((p) => ({
          ...p,
          fTitle: fold(p.title),
          fTags: fold(p.tags.join(" ")),
          fDescription: fold(p.description),
          fContent: fold(p.content),
        }))
      )
      .catch((e) => {
        pages = undefined; // try again on the next key press
        throw e;
      });
    return pages;
  };

  // Where a word starting with `term` begins, or -1
  const wordStart = (text, term) => {
    for (let i = text.indexOf(term); i !== -1; i = text.indexOf(term, i + 1)) {
      if (i === 0 || !/[a-z0-9]/.test(text[i - 1])) return i;
    }
    return -1;
  };

  const score = (page, terms) => {
    let total = 0;
    for (const term of terms) {
      const s =
        (wordStart(page.fTitle, term) !== -1 ? 10 : 0) +
        (wordStart(page.fTags, term) !== -1 ? 5 : 0) +
        (wordStart(page.fDescription, term) !== -1 ? 3 : 0) +
        (wordStart(page.fContent, term) !== -1 ? 1 : 0);
      if (!s) return 0; // every word has to match
      total += s;
    }
    return total;
  };

  const snippet = (page, terms) => {
    const at = Math.max(...terms.map((t) => wordStart(page.fContent, t)));
    if (at === -1) return page.description;
    let from = Math.max(0, at - 40);
    if (from > 0) from = page.content.indexOf(" ", from) + 1;
    return (from > 0 ? "…" : "") + page.content.slice(from, from + 160);
  };

  const render = (found, terms) => {
    results.replaceChildren(
      ...found.map((page) => {
        const link = document.createElement("a");
        link.href = page.url;
        const title = document.createElement("span");
        title.textContent = page.title;
        title.lang = page.lang;
        const text = document.createElement("span");
        text.className = "search-snippet";
        text.textContent = snippet(page, terms);
        text.lang = page.lang;
        link.append(title, text);
        const item = document.createElement("li");
        item.append(link);
        return item;
      })
    );
  };

  const update = async () => {
    const query = input.value.trim();
    clear.hidden = !input.value;
    const terms = fold(query).split(/\s+/).filter(Boolean);
    let label = "Quick Links";
    if (terms.length) {
      try {
        const list = await loadPages();
        if (input.value.trim() !== query) return; // typed on while loading
        const found = list
          .map((page) => ({ page, s: score(page, terms) }))
          .filter((r) => r.s)
          .sort((a, b) => b.s - a.s)
          .slice(0, MAX_RESULTS)
          .map((r) => r.page);
        render(found, terms);
        label = found.length ? "Results" : `No results for “${query}”`;
      } catch {
        results.replaceChildren();
        label = "Search isn’t available right now";
      }
    }
    heading.textContent = label;
    quickLinks.hidden = terms.length > 0;
    results.hidden = !terms.length;
  };

  const isOpen = () => root.classList.contains("search-open");

  const open = () => {
    root.classList.add("search-open");
    toggle.setAttribute("aria-expanded", "true");
    panel.inert = false;
    // The full "Search kristiansagi.com" doesn't fit on phones
    input.placeholder = matchMedia("(max-width: 768px)").matches ? "Search" : input.ariaLabel;
    input.focus({ preventScroll: true });
    loadPages().catch(() => {});
  };

  const close = ({ refocus = false } = {}) => {
    if (!isOpen()) return;
    root.classList.remove("search-open");
    toggle.setAttribute("aria-expanded", "false");
    if (refocus) toggle.focus({ preventScroll: true });
    panel.inert = true;
    input.value = "";
    update();
  };

  toggle.addEventListener("click", () => (isOpen() ? close() : open()));
  panel.querySelector(".search-close").addEventListener("click", () => close({ refocus: true }));
  input.addEventListener("input", update);
  clear.addEventListener("click", () => {
    input.value = "";
    update();
    input.focus();
  });

  // Enter opens the best match
  panel.querySelector("form").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!input.value.trim()) return;
    await update();
    results.querySelector("a")?.click();
  });

  // Arrow keys move between the field and the links
  panel.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    const stops = [input, ...panel.querySelectorAll(".search-list:not([hidden]) a")];
    const at = stops.indexOf(document.activeElement);
    if (at === -1) return;
    e.preventDefault();
    stops[Math.min(Math.max(at + (e.key === "ArrowDown" ? 1 : -1), 0), stops.length - 1)].focus();
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") close({ refocus: true });
  });
  document.addEventListener("click", (e) => {
    if (!panel.contains(e.target) && !toggle.contains(e.target)) close();
  });
  panel.addEventListener("focusout", (e) => {
    if (e.relatedTarget && !panel.contains(e.relatedTarget) && e.relatedTarget !== toggle) close();
  });
  // Following a link to the page we are already on, or coming back with the back button
  panel.addEventListener("click", (e) => e.target.closest("a") && close());
  window.addEventListener("pageshow", (e) => e.persisted && close());
})();
