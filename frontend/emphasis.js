// A translated text in parts, where a piece between *asterisks* is italic, e.g. "Zoektermen voor
// *Beeldt af (P180)*" (wish Olaf 2-12-2026), and a piece between **double asterisks** bold. No
// HTML is inserted: the template renders each part ({text, em, bold}) itself (EmText.vue).
export function emphasisParts(text) {
  return String(text || "")
    .split(/(\*[^*]+\*)/)
    .filter(Boolean)
    .map((part) => (part.length > 2 && part.startsWith("*") && part.endsWith("*") ? { em: part.slice(1, -1) } : { text: part }));
}

// Bold and italic: "***Beeldt af* met een regio**" is bold, with "Beeldt af" also italic.
export function richParts(text) {
  return String(text || "")
    .split("**")
    .flatMap((piece, i) => emphasisParts(piece).map((part) => ({ text: part.em ?? part.text, em: Boolean(part.em), bold: i % 2 === 1 })))
    .filter((part) => part.text);
}

// The same text without the asterisks, for a title, an aria-label or a tooltip.
export const plainText = (text) => String(text || "").replace(/\*\*/g, "").replace(/\*([^*]+)\*/g, "$1");
