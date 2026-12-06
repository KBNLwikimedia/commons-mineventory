// Components in tests get what mount.js gives every app: the tooltip directive (tooltip.js).
import { config } from "@vue/test-utils";
import { tooltip } from "./tooltip.js";

config.global.directives = { ...config.global.directives, tooltip };

// jsdom has no scrollIntoView; Codex' menus call it a moment after opening.
if (typeof Element !== "undefined" && !Element.prototype.scrollIntoView) Element.prototype.scrollIntoView = () => {};
