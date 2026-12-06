// THE tooltip of the app (wish Olaf 6-12-2026: one look, conform Codex): `v-tooltip="text"` on a
// button, link or other element shows the Codex tooltip (dark, white letters) instead of the
// browser's own `title`. Registered once for every app (mount.js), so a component needs no import.
// Around Codex' CdxTooltip because that one shows an empty dark box for a text that becomes empty
// later (e.g. "no tooltip while unfolded"): here an empty text removes the tooltip, a filled one
// brings it (back), and an unchanged text does nothing. And Codex puts the tooltip element beside the
// element it explains, inside a part Vue renders: when Vue then moves or replaces that element (a
// pencil that moves to another length of a description) it finds a node it does not know and breaks
// off halfway ("insertBefore ... not a child", Olaf 6-12-2026). So the tooltip element goes into
// <body>, outside everything Vue renders; Codex positions it there just as well (floating-ui).
import { CdxTooltip } from "@wikimedia/codex";

const empty = (value) => value === null || value === undefined || value === false || String(value).trim() === "";

function drop(el) {
  if (!el.tooltip) return;
  el.tooltip.remove();
  el.tooltip = null;
  el.removeAttribute("aria-describedby");
}

function toBody(el) {
  const tip = el.tooltip?.tooltipElement;
  const body = el.ownerDocument?.body;
  if (tip && body && tip.parentNode !== body) body.appendChild(tip);
}

export const tooltip = {
  mounted(el, binding) {
    if (empty(binding.value)) return;
    CdxTooltip.mounted(el, binding);
    toBody(el);
  },
  updated(el, binding) {
    if (empty(binding.value)) return drop(el);
    if (el.tooltip && binding.value === binding.oldValue) return;
    CdxTooltip.updated(el, binding);
    toBody(el);
  },
  beforeUnmount(el) {
    drop(el);
  },
};

export function installTooltip(app) {
  app.directive("tooltip", tooltip);
}
