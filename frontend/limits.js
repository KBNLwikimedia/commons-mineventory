// The longest text per kind of field (backlog 18d, wish Olaf 1-12-2026). The server checks the
// same limits (cutter/invoer.py) and also takes out emoji and invisible characters; here a field
// simply takes no more characters, with a counter as you get near the end (CharCount.vue). Every free
// text field of the app has one of these, with that counter (wish Olaf 8-12-2026): one mechanism.
export const LIMITS = {
  short: 100, // a name, a search term, an own search on Wikidata, a filter, a date
  search: 300, // a search with several terms ("man, sailor hat")
  hint: 300, // a hint for the AI
  caption: 250, // a caption, as on Commons
  category: 255, // a category on Commons (a page title: 255 bytes there)
  filename: 240, // a file name on Commons (255 bytes there; room for "(2)", cutter/concept.py)
  reason: 300, // a reason, such as why a trademark may be shown
  meta: 500, // a line of metadata on Commons: the maker, the date
  url: 1000, // a Commons address, file name or M-id
  long: 10000, // a description, a text read from the image, an own prompt
};

// From what share of the limit the counter shows.
export const COUNT_FROM = 0.8;
