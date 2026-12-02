// Point at a part of the page after a link to it was clicked: bring it into view, give it a blue
// frame for a moment and put the focus on its field (wish Olaf 2-12-2026; first used for the
// settings under the ask button of a cut-out). Without motion when the system asks for that.
const MARK = "cc-gewezen";
const SHOWN_MS = 2000;
let lastBlock = null;
let timer = null;

export function pointTo(block, { focus = true, where = "nearest" } = {}) {
  if (!block) return;
  const calm = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  block.scrollIntoView?.({ block: where, behavior: calm ? "auto" : "smooth" });
  lastBlock?.classList.remove(MARK);
  block.classList.add(MARK);
  lastBlock = block;
  clearTimeout(timer);
  timer = setTimeout(() => {
    block.classList.remove(MARK);
    if (lastBlock === block) lastBlock = null;
  }, SHOWN_MS);
  // The field itself gets the focus (a hint can be typed at once), without a second jump.
  if (focus) block.querySelector("input:not([disabled]), textarea:not([disabled]), select:not([disabled])")?.focus({ preventScroll: true });
}
