// The longest text per kind of field (backlog 18d, wish Olaf 1-12-2026). The server checks the
// same limits (cutter/invoer.py) and also takes out emoji and invisible characters; here a field
// simply takes no more characters, with a counter as you get near the end (CharCount.vue).
export const LIMITS = {
  short: 100, // a name, a search term, an own search on Wikidata
  search: 300, // a search with several terms ("man, sailor hat")
  hint: 300, // a hint for the AI
  caption: 250, // a caption, as on Commons
  long: 10000, // a description, a text read from the image, an own prompt
};

// From what share of the limit the counter shows.
export const COUNT_FROM = 0.8;
