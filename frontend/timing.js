// Doing something a moment after the last change (typing, a slider), one way everywhere (wish Olaf
// 6-12-2026: no copies of the same timer code). useDebounce(ms) gives later(fn, wait = ms): a new
// call replaces the one still waiting; later.cancel() drops it, later.pending says whether one waits.
// In a component the waiting call is dropped when it closes.

import { getCurrentInstance, onBeforeUnmount } from "vue";

export function useDebounce(ms) {
  let timer = null;
  const later = (fn, wait = ms) => {
    clearTimeout(timer);
    timer = setTimeout(() => {
      timer = null;
      fn();
    }, wait);
  };
  later.cancel = () => {
    clearTimeout(timer);
    timer = null;
  };
  Object.defineProperty(later, "pending", { get: () => timer !== null });
  if (getCurrentInstance()) onBeforeUnmount(later.cancel);
  return later;
}
