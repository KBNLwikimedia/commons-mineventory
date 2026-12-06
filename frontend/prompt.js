// The actions on a prompt of your own, for a cut-out (Magnifier.vue) and for the whole image
// (PageDescribeDialog.vue) alike (wish Olaf 6-12-2026: one piece of code, not two copies): save it,
// back to the app's prompt, use an earlier one, delete one or all earlier ones. Every change gets a
// message with Undo (undo.js); an error goes to `error`.
//
// Options:
// - path(): the prompt's address; query(): its query string ("" or "?…");
// - info: a ref with the server's answer about the prompt (prompt, standaard_prompt, geschiedenis…);
// - draft, label: refs with the text and the description being typed;
// - show(answer, context): shows an answer after a change; context is what before() returned;
// - showList(answer, context): shows an answer after deleting earlier prompts (default: show);
// - before(): runs before each change (e.g. remembers which object it was about);
// - note: a useUndoMessage(); error: a ref for the error text; busy: a ref true while working.

import { del, errorText, put, withBusy } from "./api.js";
import { confirmDeleteAllVersions, confirmDeleteVersion } from "./confirm.js";
import { promptBack, promptDeleteQuestion, promptName, removeVersions } from "./undo.js";

export function usePromptActions({ t, path, query = () => "", info, draft, label, show, showList = show, before = () => null, note, error, busy = null, formatTime }) {
  const url = () => `${path()}${query()}`;

  // `done`: the message afterwards; with `undoable` it gets Undo, back to the prompt before.
  async function change(request, done, undoable = true) {
    error.value = "";
    const context = before();
    const back = promptBack(url(), info.value);
    const run = async () => {
      show(await request(url()), context);
      note.show("success", done, undoable ? async () => show(await back(), context) : null);
      return true;
    };
    const onError = (failure) => {
      error.value = errorText(t, failure);
      return false;
    };
    return busy ? withBusy(busy, run, onError) : run().catch(onError);
  }

  // The app's prompt typed back in is no prompt of your own: then back to the app's.
  const typedApp = () => draft.value.trim() === (info.value?.standaard_prompt || "").trim();
  const backToApp = () => change((address) => del(address), t("feedback.prompt_app"));
  const save = () => (typedApp() ? backToApp() : change((address) => put(address, { prompt: draft.value, label: label.value }), t("feedback.prompt_saved")));
  const useEarlier = (entry) => change((address) => put(address, { prompt: entry.tekst, label: entry.label || "" }), t("feedback.prompt_used"));

  // Deleting earlier prompts changes only the list: a change being typed in the field stays.
  function removal(options) {
    error.value = "";
    const context = before();
    return removeVersions({
      path: `${path()}/geschiedenis`, query: query(), note,
      show: (answer) => showList(answer, context),
      onError: (e) => (error.value = errorText(t, e)),
      ...(busy ? { busy: (on) => (busy.value = on) } : {}),
      ...options,
    });
  }
  const deleteEarlier = (entry) =>
    removal({
      ask: () => confirmDeleteVersion(promptDeleteQuestion(t, entry, formatTime), t, entry.tekst),
      version: entry.bewaard_op,
      done: t("feedback.prompt_deleted_which", { what: promptName(t, entry, formatTime) }),
    });
  // All earlier prompts at once (more than five; wish Olaf 2-12-2026), with Undo that brings them back.
  function deleteAllEarlier() {
    const n = info.value?.geschiedenis?.length || 0;
    return removal({
      ask: () => confirmDeleteAllVersions(t("describe.prompt_history_delete_all_confirm", { n }), t, n),
      done: t("feedback.prompts_deleted", { n }),
    });
  }

  return { change, typedApp, save, backToApp, useEarlier, deleteEarlier, deleteAllEarlier };
}
