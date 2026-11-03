"use client";

import { Check } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Select } from "@/components/ui/Select";
import { TextInput } from "@/components/ui/TextInput";
import { Link } from "@/i18n/navigation";
import { LEGAL_PATHS } from "@/lib/site.constants";
import { useWaitlistForm } from "../hooks/use-waitlist-form";
import { BUSINESS_TYPES, HONEYPOT_FIELD } from "../waitlist.constants";

// "Add another email" remounts the inner form, which resets its state.
export function WaitlistForm() {
  const [formKey, setFormKey] = useState(0);
  return <WaitlistFormBody key={formKey} onStartOver={() => setFormKey((k) => k + 1)} />;
}

function WaitlistFormBody({ onStartOver }: { onStartOver: () => void }) {
  const t = useTranslations("waitlist");
  const locale = useLocale();
  const { state, formAction, isPending, successHeadingRef } = useWaitlistForm();

  if (state.status === "success") {
    return (
      <div className="flex flex-col items-center gap-4 motion-safe:animate-rise">
        <span className="grid size-14 place-items-center rounded-full bg-black text-lime">
          <Check size={24} strokeWidth={2.6} aria-hidden />
        </span>
        <h3 ref={successHeadingRef} tabIndex={-1} className="text-title sm:text-heading">
          {t("success.title")}
        </h3>
        <p className="max-w-md text-body">{t("success.text")}</p>
        <button
          type="button"
          onClick={onStartOver}
          className="h-11 cursor-pointer rounded-full border border-black/35 px-5 text-body-sm text-black transition-colors duration-120 hover:bg-black/5"
        >
          {t("success.again")}
        </button>
      </div>
    );
  }

  const errors = state.status === "error" ? state.fieldErrors : {};
  const values = state.status === "error" ? state.values : undefined;
  const formError = state.status === "error" ? state.formError : undefined;

  return (
    <form action={formAction} noValidate className="flex w-full max-w-155 flex-col gap-3 text-left">
      <input type="hidden" name="locale" value={locale} />
      <div className="grid gap-3 sm:grid-cols-2">
        <TextInput
          onLime
          name="name"
          label={t("fields.name")}
          placeholder={t("fields.namePlaceholder")}
          autoComplete="name"
          defaultValue={values?.name}
          error={errors.name && t(`errors.${errors.name}`)}
        />
        <TextInput
          onLime
          type="email"
          name="email"
          label={t("fields.email")}
          placeholder={t("fields.emailPlaceholder")}
          autoComplete="email"
          defaultValue={values?.email}
          error={errors.email && t(`errors.${errors.email}`)}
        />
      </div>
      <Select
        onLime
        name="businessType"
        label={t("fields.businessType")}
        defaultValue={values?.businessType ?? ""}
      >
        <option value="">{t("fields.businessTypePlaceholder")}</option>
        {BUSINESS_TYPES.map((type) => (
          <option key={type} value={type}>
            {t(`businessTypes.${type}`)}
          </option>
        ))}
      </Select>

      {/* Off-screen trap for bots: people never see or reach this field. */}
      <div aria-hidden className="absolute -left-[9999px] size-px overflow-hidden">
        <label>
          {t("fields.honeypot")}
          <input type="text" name={HONEYPOT_FIELD} tabIndex={-1} autoComplete="off" />
        </label>
      </div>

      <label className="mt-1 flex items-start gap-2.5 text-label">
        <input
          type="checkbox"
          name="consent"
          defaultChecked={values?.consent}
          aria-invalid={errors.consent ? true : undefined}
          className="mt-px size-4.5 shrink-0 cursor-pointer accent-black"
        />
        <span>
          {t.rich("consent", {
            policy: (chunks) => (
              <Link href={LEGAL_PATHS.dataPolicy} prefetch={false} className="underline underline-offset-2">
                {chunks}
              </Link>
            ),
          })}
        </span>
      </label>
      {errors.consent && (
        <p className="flex items-center gap-2 text-label">
          <span aria-hidden className="size-2 shrink-0 rounded-full bg-danger" />
          {t(`errors.${errors.consent}`)}
        </p>
      )}

      {formError && (
        <p role="alert" className="rounded-md border-l-3 border-danger bg-white px-4 py-3 text-body-sm text-black">
          {t(`errors.${formError}`)}
        </p>
      )}

      <Button type="submit" size="lg" ink disabled={isPending} className="mt-2 self-center">
        {isPending ? t("submitting") : t("submit")}
      </Button>
      <p className="text-center text-label">{t("free")}</p>
    </form>
  );
}
