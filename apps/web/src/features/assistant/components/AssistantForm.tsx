"use client";

import { useId } from "react";
import { useLocale, useTranslations } from "next-intl";
import { Card, FieldMessage, Select, Textarea, TextInput } from "@/components/ui";
import {
  CONTACT_CHOICES,
  CONTACT_INPUT_TYPES,
  CONTACT_VALUE_MAX_CHARS,
  GREETING_MAX_CHARS,
  NAME_MAX_CHARS,
} from "../assistant.constants";
import { missingGreeting, normalizeText } from "../assistant.helpers";
import type { AssistantForm as Form, ContactChoice, FieldError, FieldErrors, Locale } from "../assistant.types";
import { SectionTitle } from "./SectionTitle";

type AssistantFormProps = {
  form: Form;
  // Only after a first try to save (design 2d).
  errors: FieldErrors;
  // Askit's greeting in each language, with the name as typed: the greeting's placeholder.
  defaultGreetings: Record<Locale, string>;
  onChange: (changes: Partial<Form>) => void;
  onKindChange: (kind: ContactChoice) => void;
};

// The Assistant's cards (design 2d): the business's name, the greeting in
// both languages, and the contact channel with each kind's hint.
export function AssistantForm({ form, errors, defaultGreetings, onChange, onKindChange }: AssistantFormProps) {
  const t = useTranslations("assistant");
  const kindHintId = useId();
  // The dashboard's language first.
  const languages: Locale[] = useLocale() === "es" ? ["es", "en"] : ["en", "es"];
  const missing = missingGreeting(form);
  const kind = form.contact.kind;

  // A text's error, or the channel's, in words: the channel's are its kind's own.
  function message(error: FieldError | undefined, maxChars: number): string | undefined {
    if (error === "tooLong") return t("errors.tooLong", { max: maxChars });
    if (error === "hiddenCharacters") return t("errors.hiddenCharacters");
    if (error && kind !== "none") return t(`contact.kinds.${kind}.${error}`);
    return undefined;
  }

  return (
    <>
      <Card aria-labelledby="assistant-name" className="flex flex-col gap-4">
        <SectionTitle id="assistant-name" title={t("name.title")} subtitle={t("name.subtitle")} />
        <TextInput
          label={t("name.title")}
          hideLabel
          value={form.name}
          maxLength={NAME_MAX_CHARS}
          placeholder={t("name.placeholder")}
          onChange={(e) => onChange({ name: e.target.value })}
          error={message(errors.name, NAME_MAX_CHARS)}
          hint={normalizeText(form.name) ? undefined : t("name.empty")}
        />
      </Card>

      <Card aria-labelledby="assistant-greeting" className="flex flex-col gap-4">
        <SectionTitle id="assistant-greeting" title={t("greeting.title")} subtitle={t("greeting.subtitle")} />
        <div className="flex flex-wrap gap-4">
          {languages.map((language) => {
            const field = language === "en" ? "greeting_en" : "greeting_es";
            return (
              <Textarea
                key={language}
                lang={language}
                className="min-w-0 flex-1 basis-70"
                label={t(`languages.${language}`)}
                value={form[field]}
                maxLength={GREETING_MAX_CHARS}
                placeholder={defaultGreetings[language]}
                onChange={(e) => onChange({ [field]: e.target.value })}
                error={message(errors[field], GREETING_MAX_CHARS)}
                hint={missing === language ? t(`greeting.missing.${language}`) : undefined}
                warning
                counter={t("greeting.count", { count: form[field].length, max: GREETING_MAX_CHARS })}
              />
            );
          })}
        </div>
      </Card>

      <Card aria-labelledby="assistant-contact" className="flex flex-col gap-4">
        <SectionTitle id="assistant-contact" title={t("contact.title")} subtitle={t("contact.subtitle")} />
        <div className="flex flex-wrap items-start gap-4">
          <div className="flex min-w-0 flex-1 basis-50 flex-col gap-2 sm:max-w-80">
            <Select
              label={t("contact.kind")}
              value={kind}
              aria-describedby={kind === "none" ? kindHintId : undefined}
              onChange={(e) => onKindChange(CONTACT_CHOICES.find((choice) => choice === e.target.value) ?? "none")}
            >
              {CONTACT_CHOICES.map((choice) => (
                <option key={choice} value={choice}>
                  {t(`contact.kinds.${choice}.label`)}
                </option>
              ))}
            </Select>
            {kind === "none" && <FieldMessage id={kindHintId} hint={t("contact.kinds.none.hint")} />}
          </div>
          {kind !== "none" && (
            <TextInput
              className="min-w-0 flex-2 basis-70"
              type={CONTACT_INPUT_TYPES[kind]}
              label={t(`contact.kinds.${kind}.value`)}
              value={form.contact.value}
              maxLength={CONTACT_VALUE_MAX_CHARS}
              placeholder={t(`contact.kinds.${kind}.placeholder`)}
              onChange={(e) => onChange({ contact: { kind, value: e.target.value } })}
              error={message(errors.contact, CONTACT_VALUE_MAX_CHARS)}
              hint={t(`contact.kinds.${kind}.hint`)}
            />
          )}
        </div>
      </Card>
    </>
  );
}
