// THE tooltip of the app (wish Olaf 6-12-2026: one look, conform Codex): `v-tooltip="text"` on a
// button, link or other element shows the Codex tooltip (dark, white letters) instead of the
// browser's own `title`. Registered once for every app (mount.js), so a component needs no import.
// Around Codex' CdxTooltip because that one shows an empty dark box for a text that becomes empty
// later (e.g. "no tooltip while unfolded"): here an empty text removes the tooltip, a filled one
// brings it (back), and an unchanged text does nothing.
import { CdxTooltip } from "@wikimedia/codex";

const empty = (value) => value === null || value === undefined || value === false || String(value).trim() === "";

function drop(el) {
  if (!el.tooltip) return;
  el.tooltip.remove();
  el.tooltip = null;
  el.removeAttribute("aria-describedby");
}

export const tooltip = {
  mounted(el, binding) {
    if (!empty(binding.value)) CdxTooltip.mounted(el, binding);
  },
  updated(el, binding) {
    if (empty(binding.value)) return drop(el);
    if (el.tooltip && binding.value === binding.oldValue) return;
    CdxTooltip.updated(el, binding);
  },
  beforeUnmount(el) {
    drop(el);
  },
};

export function installTooltip(app) {
  app.directive("tooltip", tooltip);
}
