<!--
  Your short description of a prompt of your own: a title, a few tags or a version (wish Olaf
  2-12-2026). It is saved with the prompt and shown in the earlier prompts. Used for a cut-out
  (Magnifier.vue) and for the whole image (PageDescribeDialog.vue).
-->
<template>
  <cdx-field class="cc-prompt-label" :optional="true" :optional-flag="t('confirm.optional')" :disabled="disabled">
    <template #label>{{ t("describe.prompt_label") }}</template>
    <template #description>{{ t("describe.prompt_label_help") }}</template>
    <cdx-text-input :model-value="modelValue" clearable :maxlength="LIMITS.short" :disabled="disabled" :placeholder="t('describe.prompt_label_placeholder')" @update:model-value="emit('update:modelValue', $event)" /><char-count :text="modelValue" :max="LIMITS.short" />
  </cdx-field>
</template>

<script setup>
import CharCount from "./CharCount.vue";
import { CdxField, CdxTextInput } from "@wikimedia/codex";
import { LIMITS } from "../limits.js";
import { useT } from "../i18n.js";

defineProps({ modelValue: { type: String, default: "" }, disabled: { type: Boolean, default: false } });
const emit = defineEmits(["update:modelValue"]);
const t = useT();
</script>
