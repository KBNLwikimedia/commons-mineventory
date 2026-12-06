// Feedback after an action that changed something, with Undo where it can be undone (wish Olaf
// 13-11-2026): one message per place, in the colours of 10.4, that stays until it is closed.
// useUndoMessage() keeps that message for a component (UndoMessage.vue shows it); the helpers below
// make the usual "put the previous version back" undo functions, so no component writes its own.
import { reactive } from "vue";
import { del, errorText, post, put } from "./api.js";

let lastId = 0;

/* The words on every Undo button or link: "↶ Ongedaan maken", or "↶ " + another `label`. */
export const undoLabel = (t, label = "") => (label && label.startsWith("↶") ? label : `↶ ${label || t("magnifier.undo")}`);

/* Run an undo and say how it went, one way for every message in the app (wish Olaf 6-12-2026):
   `report(type, text)` gets "success" with `done` (or "Ongedaan gemaakt.") or "error" with the
   error; `onError(error)` handles an error itself instead. Used by useUndoMessage below and by the
   notices of the main page (CutterApp.vue). */
export async function runUndo(run, t, report, done = "", onError = null) {
  try {
    await run();
    report("success", done || t("feedback.undone"));
  } catch (error) {
    if (onError) onError(error);
    else report("error", errorText(t, error));
  }
}

/* The message of one place: show(type, text, undo, {label, done}) replaces the previous one.
   `undo` (optional) is an async function; undo() runs it, then shows `done` (or "Ongedaan gemaakt.")
   in green, or the error in red. `label` replaces "↶ Ongedaan maken" on the button. */
export function useUndoMessage(t) {
  const note = reactive({
    message: null,
    busy: false,
    show(type, text, undo = null, { label = "", done = "" } = {}) {
      note.message = { id: ++lastId, type, text, undo, label, done };
    },
    async undo() {
      const shown = note.message;
      if (!shown?.undo || note.busy) return;
      note.busy = true;
      await runUndo(shown.undo, t, (type, text) => note.show(type, text), shown.done);
      note.busy = false;
    },
    clear() {
      note.message = null;
    },
  });
  return note;
}

// The id of a description version, as the server gives it (beschrijving.py, version()):
// when it was edited by hand, else when the AI made it. "" without a description.
export const descriptionVersion = (description) => (description && (description.bewerkt_op || description.tijdstempel)) || "";

// The same for the description of the whole image (page_description_version()); "" when the
// overview has no description.
export function pageDescriptionVersion(overview) {
  if (!overview || !["paginasoort", "paginasoort_en", "samenvatting", "samenvatting_en", "tekst"].some((field) => overview[field])) return "";
  return overview.bewerkt_op || (overview.delen?.beschrijving || overview).tijdstempel || "";
}

/* Undo of a change of version: PUT {key: value} back to `path` (a description by its "versie", an
   AI-completed version by its "sleutel"); without an earlier one, DELETE `path` instead. */
export function versionBack(path, key, value) {
  return () => (value ? put(path, { [key]: value }) : del(path));
}

/* Undo of a change of your own prompt: the text that was yours before, with its description
   (label), or back to the app's prompt when there was none (`info`: the prompt answer before
   the change). */
export function promptBack(path, info) {
  const own = info?.eigen ? info.eigen_prompt : null;
  return () => (own?.tekst ? put(path, { prompt: own.tekst, label: own.label || "" }) : del(path));
}

/* Which prompt goes, in one line: "Je eigen prompt: “alleen schild” (bewaard …)" with your
   description, else without; or the app's (wish Olaf 2-12-2026). */
export function promptLine(t, info, formatTime) {
  if (!info?.eigen) return t("describe.prompt_app");
  const time = formatTime(info.eigen_prompt?.bewaard_op);
  return info.eigen_prompt?.label ? t("describe.prompt_own_label_on", { label: info.eigen_prompt.label, time }) : t("describe.prompt_own_on", { time });
}

/* The question before removing an earlier prompt: with its description (in bold) and when it was
   saved, so it is clear which one goes (wish Olaf 2-12-2026). */
export function promptDeleteQuestion(t, entry, formatTime) {
  const time = formatTime(entry?.bewaard_op);
  return entry?.label ? t("describe.prompt_history_delete_label", { label: entry.label, time }) : t("describe.prompt_history_delete_time", { time });
}

/* The question before removing an earlier description: which version, by its time in bold (wish
   Olaf 2-12-2026). Edited by hand: when, and the AI answer it is based on; else the AI answer. */
export function versionDeleteQuestion(t, entry, formatTime) {
  const when = versionWhen(t, entry, formatTime);
  return when ? t("describe.history_delete_which", { when }) : t("describe.history_delete_confirm");
}

/* Which description version, in words: "het AI-antwoord van …", or "met de hand aangepast op …,
   gebaseerd op het AI-antwoord van …"; "" without a time. */
export function versionWhen(t, entry, formatTime) {
  const made = entry?.tijdstempel ? formatTime(entry.tijdstempel) : "";
  const byHand = Boolean(entry?.bewerkt_op) && entry.bewerkt !== false;
  if (byHand) return made ? t("describe.version_by_hand_from", { edited: formatTime(entry.bewerkt_op), made }) : t("describe.version_by_hand", { edited: formatTime(entry.bewerkt_op) });
  return made ? t("describe.version_ai", { made }) : "";
}

/* What a message after deleting one earlier prompt names: its description and when it was saved. */
export const promptName = (t, entry, formatTime) =>
  entry?.label ? t("feedback.prompt_name_label", { label: entry.label, time: formatTime(entry.bewaard_op) }) : t("feedback.prompt_name", { time: formatTime(entry?.bewaard_op) });

/* Removing earlier versions, one way for every history (wish Olaf 2-12-2026; on the server
   cutter/versies.py): `ask()` first; then DELETE `path`/<version> (one) or `path` (all, without
   `version`), `show` the answer, and a message in `note` that stays, with Undo: POST `path`
   {terugzetten: true} brings back what went. `query` comes after both paths; `busy(on)` and
   `onError(failure)` are optional. */
export async function removeVersions({ ask, path, version, query = "", show, note, done, onError, busy }) {
  if (!(await ask())) return false;
  busy?.(true);
  try {
    show(await del(version == null ? `${path}${query}` : `${path}/${encodeURIComponent(version)}${query}`));
    note.show("success", done, async () => show(await post(`${path}${query}`, { terugzetten: true })));
    return true;
  } catch (failure) {
    onError?.(failure);
    return false;
  } finally {
    busy?.(false);
  }
}
