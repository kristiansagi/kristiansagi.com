// After a click, browsers keep a button in its :hover state until the mouse
// moves again: e.g. Résumé → save dialog → Esc, or Back to a cached page.
// Mark the clicked button and clear the mark once the pointer is elsewhere.
document.addEventListener("click", (event) => {
  const el = event.target.closest(".buttons .button, .newsroom-share a, .newsroom-share button, .post-tags a");
  if (!el) return;
  el.classList.add("hover-off");

  const clear = (e) => {
    if (e.type === "pointermove" && el.contains(e.target)) return;
    el.classList.remove("hover-off");
    document.removeEventListener("pointermove", clear);
    el.removeEventListener("pointerleave", clear);
  };
  document.addEventListener("pointermove", clear);
  el.addEventListener("pointerleave", clear);
});
