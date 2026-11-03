"use client";

// Interactive pieces of the reference page.

import { useTranslations } from "next-intl";
import { useCallback, useEffect, useState } from "react";
import {
  appIcons,
  Button,
  IconButton,
  SegmentedControl,
  SideMenu,
  Toast,
} from "@/components/ui";

type CardShadow = "none" | "typical" | "optimized";

// Applies the card shadow preference to the whole page, instantly, the same
// way the Account setting will (a data attribute that sets --card-shadow).
export function CardShadowPicker() {
  const t = useTranslations("DesignSystem.cardShadow");

  useEffect(() => {
    const root = document.documentElement;
    return () => {
      delete root.dataset.cardShadow;
    };
  }, []);

  return (
    <SegmentedControl<CardShadow>
      label={t("label")}
      defaultValue="none"
      onValueChange={(value) => {
        document.documentElement.dataset.cardShadow = value;
      }}
      options={[
        { value: "none", label: t("none") },
        { value: "typical", label: t("typical") },
        { value: "optimized", label: t("optimized") },
      ]}
    />
  );
}

type Theme = "light" | "dark" | "system";

// Light by default. Sets data-theme on <html>, which switches every
// light-dark() token at once.
export function ThemePicker() {
  const t = useTranslations("DesignSystem.theme");

  useEffect(() => {
    const root = document.documentElement;
    return () => {
      delete root.dataset.theme;
    };
  }, []);

  return (
    <SegmentedControl<Theme>
      label={t("label")}
      defaultValue="light"
      onValueChange={(value) => {
        document.documentElement.dataset.theme = value;
      }}
      options={[
        { value: "light", label: t("light") },
        { value: "dark", label: t("dark") },
        { value: "system", label: t("system") },
      ]}
    />
  );
}

export function ToastDemo() {
  const t = useTranslations("DesignSystem.components.toast");
  const [toast, setToast] = useState<"default" | "error" | null>(null);
  const close = useCallback(() => setToast(null), []);

  function show(tone: "default" | "error") {
    // Re-open so the 4s timer and the announcement restart.
    setToast(null);
    requestAnimationFrame(() => setToast(tone));
  }

  return (
    <div className="flex flex-wrap gap-2">
      <Button variant="secondary" onClick={() => show("default")}>
        {t("show")}
      </Button>
      <Button variant="secondary" onClick={() => show("error")}>
        {t("showError")}
      </Button>
      <Toast open={toast !== null} onClose={close} tone={toast ?? "default"}>
        {toast === "error" ? t("error") : t("message")}
      </Toast>
    </div>
  );
}

const menuItems = [
  "overview",
  "documents",
  "conversations",
  "assistant",
  "widget",
  "test",
  "uncovered",
  "usage",
  "billing",
  "account",
  "support",
] as const;

export function SideMenuDemo() {
  const t = useTranslations("DesignSystem");
  const [open, setOpen] = useState(false);

  return (
    <>
      <IconButton
        icon={appIcons.menu}
        label={t("components.sideMenu.open")}
        size={44}
        onClick={() => setOpen(true)}
      />
      <SideMenu
        open={open}
        onClose={() => setOpen(false)}
        label={t("components.sideMenu.label")}
        closeLabel={t("components.sideMenu.close")}
        header={<span className="text-card-title">askit</span>}
        items={menuItems.map((key) => ({
          href: `#${key}`,
          label: t(`icons.${key}`),
          icon: appIcons[key],
          active: key === "documents",
        }))}
      />
    </>
  );
}
