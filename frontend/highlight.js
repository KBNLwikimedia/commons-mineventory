// Marking where a search text occurs in a text (wish Olaf 8-12-2026: in the list of kinds, the found
// words highlighted), case and accents aside, as the search itself (kindHasText in kinds.js).
// Returns the text in parts [{text, hit}], every occurrence a part with hit = true.

const base = (char) => char.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

export function matchParts(text, search) {
  const source = String(text ?? "");
  const wanted = base(String(search ?? "")).trim();
  if (!wanted || !source) return [{ text: source, hit: false }];
  // The text without accents, with for each of its letters the position in the original.
  let plain = "";
  const from = [];
  for (let i = 0; i < source.length; i += 1) {
    const letters = base(source[i]);
    for (const letter of letters) {
      plain += letter;
      from.push(i);
    }
  }
  const parts = [];
  let done = 0;
  let at = plain.indexOf(wanted);
  while (at !== -1) {
    const start = from[at];
    const end = from[at + wanted.length - 1] + 1;
    if (start > done) parts.push({ text: source.slice(done, start), hit: false });
    parts.push({ text: source.slice(start, end), hit: true });
    done = end;
    at = plain.indexOf(wanted, at + wanted.length);
  }
  if (done < source.length) parts.push({ text: source.slice(done), hit: false });
  return parts;
}
