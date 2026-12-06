// A small translation function for the Vue components (functional design 3):
// the same frontend/i18n/<taal>.json files the Jinja templates use, embedded
// by Flask in the page. A missing key shows the key itself.
import { inject } from "vue";

export function translate(messages, key, params = {}) {
  const text = messages[key] ?? key;
  return text.replace(/\{(\w+)\}/g, (match, name) => (name in params ? String(params[name]) : match));
}

export function createI18n(messages, language = "en") {
  const t = (key, params) => translate(messages, key, params);
  return {
    t,
    language,
    install(app) {
      app.config.globalProperties.$t = t;
      app.provide("t", t);
      app.provide("language", language);
    },
  };
}

export function useT() {
  return inject("t", (key) => key);
}

// Amounts in dollars, in the interface language.
export function money(amount, language = "en") {
  return new Intl.NumberFormat(language === "nl" ? "nl-NL" : "en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
    maximumFractionDigits: 4,
  }).format(amount || 0);
}

// A price as on a button: "($0.01)" when it is paid (live mode), else the word for free.
/* A moment shown in the app, always to the second (wish Olaf 13-11-2026): "13 nov 2026, 12:24:07".
   `dateStyle` "short" for the compact lines under earlier versions. Empty for no value. */
export function formatStamp(value, language = "nl", dateStyle = "medium") {
  return formatDate(value, language, { dateStyle, timeStyle: "medium" });
}

// The locale for dates and numbers in the interface language: Dutch, or British English.
export function locale(language) {
  return language === "en" ? "en-GB" : "nl-NL";
}

// A date (ISO text, number or Date) in the interface language with Intl options; "" when there is
// none or it is not a date. One place for every date in the app (wish Olaf 6-12-2026).
export function formatDate(value, language = "nl", options = { dateStyle: "medium" }) {
  if (value === null || value === undefined || value === "") return "";
  const date = value instanceof Date ? value : new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return new Intl.DateTimeFormat(locale(language), options).format(date);
}

// The price on a button or beside an action, one way everywhere (wish Olaf 6-12-2026): "(US$ 0,0005)"
// or "(gratis)"; `brackets: false` without brackets ("gratis"), `estimate` with "±" before the amount,
// `free` another text when free (e.g. "": nothing).
export function priceLabel(amount, paid, language, t, { brackets = true, estimate = false, free } = {}) {
  if (!paid) return free ?? t(brackets ? "panel.free" : "describe.free_short");
  const shown = `${estimate ? "± " : ""}${money(amount, language)}`;
  return brackets ? `(${shown})` : shown;
}
