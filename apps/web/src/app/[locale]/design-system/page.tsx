import { ArrowRight } from "lucide-react";
import type { Metadata } from "next";
import { useFormatter, useTranslations } from "next-intl";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { use, type ReactNode } from "react";
import { LocaleSwitcher } from "@/components/LocaleSwitcher";
import {
  appIcons,
  BarChart,
  BotBubble,
  Button,
  Card,
  CitedPassage,
  CustomerBubble,
  EmptyState,
  IconButton,
  Kpi,
  KpiRow,
  ProgressBar,
  SegmentedControl,
  Skeleton,
  SourceChip,
  StatusBadge,
  SuggestedQuestions,
  Textarea,
  TextInput,
  Toggle,
  UploadZone,
  ValueTag,
  type AppIconName,
} from "@/components/ui";
import { cx } from "@/lib/cx";
import { CardShadowPicker, SideMenuDemo, ThemePicker, ToastDemo } from "./demos";

export async function generateMetadata({
  params,
}: PageProps<"/[locale]/design-system">): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "DesignSystem" });

  return {
    title: t("metaTitle"),
    description: t("intro"),
    robots: { index: false },
  };
}

const colorGroups = [
  {
    key: "surfaces",
    colors: [
      { key: "canvas", className: "bg-canvas", light: "#E4E4E4", dark: "#0F0F0F" },
      { key: "card", className: "bg-card", light: "#FFFFFF", dark: "#1A1A1A" },
      { key: "inset", className: "bg-inset", light: "#E8E8E8", dark: "#242424" },
      { key: "control", className: "bg-control", light: "#F2F2F2", dark: "#2E2E2E" },
      { key: "raised", className: "bg-raised", light: "#FFFFFF", dark: "#383838" },
      { key: "inverse", className: "bg-inverse", light: "#262626", dark: "#F2F2F2" },
      { key: "ink", className: "bg-ink", light: "#000000", dark: "#FFFFFF" },
    ],
  },
  {
    key: "accent",
    colors: [
      { key: "lime", className: "bg-lime", light: "#C7F33C", dark: "#C7F33C" },
      { key: "limePale", className: "bg-lime-pale", light: "#E1F2AE", dark: "rgba(199,243,60,.22)" },
    ],
  },
  {
    key: "text",
    colors: [
      { key: "fg", className: "bg-fg", light: "#1C1C1C", dark: "#F5F5F5" },
      { key: "fgMuted", className: "bg-fg-muted", light: "#5E5E5E", dark: "#A3A3A3" },
    ],
  },
  {
    key: "semantic",
    colors: [
      { key: "warning", className: "bg-warning", light: "#F5B544", dark: "#F5B544" },
      { key: "danger", className: "bg-danger", light: "#E5484D", dark: "#E5484D" },
    ],
  },
  {
    key: "lines",
    colors: [
      { key: "neutral", className: "bg-neutral", light: "#8C8C8C", dark: "#737373" },
      { key: "hatch", className: "bg-stripe", light: "#8C8C8C", dark: "#5A5A5A" },
      { key: "separator", className: "bg-separator", light: "#E8E8E8", dark: "#2E2E2E" },
      { key: "outline", className: "bg-outline", light: "rgba(0,0,0,.3)", dark: "rgba(255,255,255,.3)" },
      { key: "dash", className: "bg-dash", light: "rgba(0,0,0,.25)", dark: "rgba(255,255,255,.25)" },
      { key: "scrim", className: "bg-scrim", light: "rgba(0,0,0,.32)", dark: "rgba(0,0,0,.6)" },
    ],
  },
] as const;

const typeScale = [
  { token: "kpi-hero", className: "text-kpi-hero", spec: "56 / 56 · 300 · −0.04em" },
  { token: "display", className: "text-display", spec: "48 / 52 · 300 · −0.03em" },
  { token: "heading", className: "text-heading", spec: "34 / 40 · 400 · −0.02em" },
  { token: "title", className: "text-title", spec: "28 / 34 · 400 · −0.02em" },
  { token: "card-title", className: "text-card-title", spec: "20 / 26 · 400 · −0.01em" },
  { token: "name", className: "text-name", spec: "18 / 24 · 400 · −0.01em" },
  { token: "body", className: "text-body", spec: "16 / 24 · 400" },
  { token: "body-sm", className: "text-body-sm", spec: "14 / 20 · 400" },
  { token: "label", className: "text-label", spec: "13 / 18 · 400" },
  { token: "caption", className: "text-caption", spec: "12 / 16 · 400" },
  { token: "micro", className: "text-micro", spec: "11 / 14 · 500" },
] as const;

const spacingScale = [4, 8, 12, 16, 20, 24, 32, 48];

const layoutRules = [
  { key: "cardGap", value: "16 · 16 · 12" },
  { key: "cardPadding", value: "20 · 20 · 16" },
  { key: "pageMargin", value: "32 · 24 · 16" },
  { key: "breakpoints", value: "≥ 1024 · 640–1024 · < 640" },
  { key: "touchTarget", value: "40 × 40 · 44 × 44" },
] as const;

const radii = [
  { key: "valueTag", className: "rounded-sm", value: "8" },
  { key: "segment", className: "rounded-md", value: "12" },
  { key: "inner", className: "rounded-lg", value: "16" },
  { key: "card", className: "rounded-xl", value: "24" },
  { key: "panel", className: "rounded-2xl", value: "32" },
  { key: "pill", className: "rounded-full", value: "9999" },
] as const;

const cardShadows = [
  { key: "none", css: "none" },
  { key: "typical", css: "0 6px 6px hsl(0deg 0% 0% / 0.3)" },
  {
    key: "optimized",
    css: "0 1px 1px, 0 2px 2px, 0 4px 4px, 0 8px 8px, 0 16px 16px · hsl(0deg 0% 0% / 0.075)",
  },
] as const;

const uiShadows = [
  { key: "segment", className: "shadow-segment" },
  { key: "bottomBar", className: "shadow-bottom-bar" },
  { key: "popover", className: "shadow-popover" },
  { key: "widget", className: "shadow-widget" },
] as const;

// Two weeks of questions, the last one today.
const chartDays = [3, 5, 2, 0, 6, 8, 4, 7, 9, 5, 0, 6, 10, 7];

export default function DesignSystemPage({
  params,
}: PageProps<"/[locale]/design-system">) {
  const { locale } = use(params);
  setRequestLocale(locale);

  const t = useTranslations("DesignSystem");
  const format = useFormatter();

  return (
    <main className="mx-auto flex w-full max-w-6xl flex-col gap-12 px-4 py-8 sm:px-6 lg:px-8 lg:py-12">
      <header className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
        <div className="flex max-w-2xl flex-col gap-2">
          <p className="text-caption text-fg-muted">{t("eyebrow")}</p>
          <h1 className="text-title sm:text-display">{t("title")}</h1>
          <p className="text-body text-fg-muted">{t("intro")}</p>
        </div>
        <div className="flex flex-col items-start gap-3 lg:items-end">
          <LocaleSwitcher />
          <ThemePicker />
          <CardShadowPicker />
          <p className="text-caption text-fg-muted">{t("cardShadow.hint")}</p>
        </div>
      </header>

      {/* Themes side by side */}
      <Section id="themes" title={t("sections.themes.title")} description={t("sections.themes.description")}>
        <div className="grid gap-3 sm:gap-4 lg:grid-cols-2">
          {(["light", "dark"] as const).map((theme) => (
            <div key={theme} data-theme={theme} className="flex flex-col gap-3 rounded-2xl bg-canvas p-4 text-fg outline-1 -outline-offset-1 outline-fg/10 sm:p-5">
              <span className="text-label text-fg-muted">{t(`theme.${theme}`)}</span>
              <Card className="flex flex-col gap-3">
                <div className="flex items-center justify-between gap-3">
                  <h3 className="text-card-title">{t("themes.cardTitle")}</h3>
                  <StatusBadge status="ready">{t("components.status.ready")}</StatusBadge>
                </div>
                <CustomerBubble>{t("components.chat.question")}</CustomerBubble>
                <BotBubble>
                  <p>{t("components.chat.answer")}</p>
                  <div className="flex flex-wrap gap-1.5">
                    <SourceChip file="menu-la-terraza.pdf" location={t("components.chat.page", { n: 3 })} />
                  </div>
                </BotBubble>
                <div className="flex flex-wrap items-center gap-2">
                  <Button>{t("components.buttons.primary")}</Button>
                  <Button variant="secondary">{t("components.buttons.secondary")}</Button>
                  <IconButton icon={appIcons.filters} label={t("icons.filters")} active />
                  <ValueTag>+9%</ValueTag>
                </div>
              </Card>
            </div>
          ))}
        </div>
      </Section>

      {/* Colors */}
      <Section id="colors" title={t("sections.colors.title")} description={t("sections.colors.description")}>
        <Card className="flex flex-col gap-8">
          {colorGroups.map((group) => (
            <div key={group.key} className="flex flex-col gap-3">
              <h3 className="text-card-title">{t(`colors.groups.${group.key}`)}</h3>
              <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
                {group.colors.map((color) => (
                  <li key={color.key} className="flex flex-col gap-2">
                    <span
                      aria-hidden
                      className={cx(
                        "h-16 rounded-lg outline-1 -outline-offset-1 outline-fg/10",
                        color.className,
                      )}
                    />
                    <span className="text-body-sm">{t(`colors.items.${color.key}.name`)}</span>
                    <span className="flex flex-col text-caption text-fg-muted">
                      <code>{t("theme.light")} {color.light}</code>
                      <code>{t("theme.dark")} {color.dark}</code>
                    </span>
                    <span className="text-caption text-fg-muted">{t(`colors.items.${color.key}.usage`)}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
          <p className="rounded-lg bg-control p-4 text-body-sm">{t("colors.limeRule")}</p>
        </Card>
      </Section>

      {/* Typography */}
      <Section id="typography" title={t("sections.typography.title")} description={t("sections.typography.description")}>
        <Card className="flex flex-col">
          {typeScale.map((style, i) => (
            <div
              key={style.token}
              className={cx(
                "grid gap-2 py-4 lg:grid-cols-[220px_1fr] lg:items-baseline lg:gap-6",
                i > 0 && "border-t border-separator",
              )}
            >
              <div className="flex flex-col">
                <code className="text-body-sm">{style.token}</code>
                <span className="text-caption text-fg-muted">{style.spec}</span>
              </div>
              <p className={cx(style.className, "min-w-0 break-words")}>
                {t(`typography.samples.${style.token}`)}
              </p>
            </div>
          ))}
          <div className="grid gap-2 border-t border-separator py-4 lg:grid-cols-[220px_1fr] lg:items-baseline lg:gap-6">
            <div className="flex flex-col">
              <code className="text-body-sm">unit</code>
              <span className="text-caption text-fg-muted">0.45 × · 300–400</span>
            </div>
            <div className="flex flex-col gap-1">
              <span className="text-label">{t("typography.kpiLabel")}</span>
              <span className="text-heading tabular-nums">
                {format.number(2.4, { maximumFractionDigits: 1 })}
                <span className="text-unit ml-1">MB</span>
              </span>
              <span className="text-caption text-fg-muted">{t("typography.kpiSub")}</span>
            </div>
          </div>
        </Card>
      </Section>

      {/* Spacing, radii, borders */}
      <Section id="spacing" title={t("sections.spacing.title")} description={t("sections.spacing.description")}>
        <div className="grid gap-3 sm:gap-4 lg:grid-cols-2">
          <Card className="flex flex-col gap-4">
            <h3 className="text-card-title">{t("spacing.scaleTitle")}</h3>
            <ul className="flex flex-col gap-2">
              {spacingScale.map((px) => (
                <li key={px} className="flex items-center gap-4">
                  <code className="w-8 text-caption text-fg-muted">{px}</code>
                  <span className="h-4 rounded-sm bg-lime-pale" style={{ width: px * 4 }} />
                </li>
              ))}
            </ul>
            <p className="text-caption text-fg-muted">{t("spacing.smallSteps")}</p>
          </Card>
          <Card className="flex flex-col gap-4">
            <h3 className="text-card-title">{t("spacing.layoutTitle")}</h3>
            <p className="text-caption text-fg-muted">{t("spacing.layoutColumns")}</p>
            <dl className="flex flex-col">
              {layoutRules.map((rule, i) => (
                <div
                  key={rule.key}
                  className={cx(
                    "flex items-baseline justify-between gap-4 py-3",
                    i > 0 && "border-t border-separator",
                  )}
                >
                  <dt className="text-body-sm">{t(`spacing.rules.${rule.key}`)}</dt>
                  <dd className="text-right text-body-sm text-fg-muted tabular-nums">{rule.value}</dd>
                </div>
              ))}
            </dl>
          </Card>
          <Card className="flex flex-col gap-4 lg:col-span-2">
            <h3 className="text-card-title">{t("radii.title")}</h3>
            <ul className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
              {radii.map((radius) => (
                <li key={radius.key} className="flex flex-col gap-2">
                  <span aria-hidden className={cx("h-20 bg-inset", radius.className)} />
                  <span className="text-body-sm">{t(`radii.items.${radius.key}`)}</span>
                  <code className="text-caption text-fg-muted">{radius.value}</code>
                </li>
              ))}
            </ul>
          </Card>
          <Card className="flex flex-col gap-4 lg:col-span-2">
            <h3 className="text-card-title">{t("borders.title")}</h3>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <div className="flex h-11 items-center justify-center rounded-full border border-outline text-body-sm">
                {t("borders.outline")}
              </div>
              <div className="flex h-11 items-center justify-center rounded-lg border border-dashed border-dash text-body-sm">
                {t("borders.dashed")}
              </div>
              <div className="flex h-11 items-center justify-center border-t border-separator text-body-sm">
                {t("borders.separator")}
              </div>
              <div className="flex h-11 items-center rounded-md border-l-3 border-warning bg-control px-4 text-body-sm">
                {t("borders.state")}
              </div>
            </div>
            <p className="text-caption text-fg-muted">{t("borders.note")}</p>
          </Card>
        </div>
      </Section>

      {/* Shadows */}
      <Section id="shadows" title={t("sections.shadows.title")} description={t("sections.shadows.description")}>
        <div className="grid gap-3 sm:grid-cols-3 sm:gap-4">
          {cardShadows.map((shadow) => (
            <div key={shadow.key} data-card-shadow={shadow.key}>
              <Card className="flex h-full flex-col gap-2">
                <h3 className="text-card-title">{t(`cardShadow.${shadow.key}`)}</h3>
                <code className="text-caption text-fg-muted">{shadow.css}</code>
                {shadow.key === "none" && (
                  <span className="mt-auto pt-2">
                    <ValueTag>{t("shadows.default")}</ValueTag>
                  </span>
                )}
              </Card>
            </div>
          ))}
        </div>
        <Card className="flex flex-col gap-4">
          <h3 className="text-card-title">{t("shadows.uiTitle")}</h3>
          <ul className="grid grid-cols-2 gap-6 rounded-lg bg-canvas p-6 lg:grid-cols-4">
            {uiShadows.map((shadow) => (
              <li key={shadow.key} className="flex flex-col gap-3">
                <span aria-hidden className={cx("h-16 rounded-lg bg-card", shadow.className)} />
                <span className="text-body-sm">{t(`shadows.ui.${shadow.key}`)}</span>
              </li>
            ))}
          </ul>
        </Card>
      </Section>

      {/* Icons */}
      <Section id="icons" title={t("sections.icons.title")} description={t("sections.icons.description")}>
        <Card className="flex flex-col gap-6">
          <ul className="grid grid-cols-2 gap-x-4 gap-y-5 sm:grid-cols-3 lg:grid-cols-5">
            {(Object.keys(appIcons) as AppIconName[]).map((key) => {
              const Icon = appIcons[key];
              return (
                <li key={key} className="flex items-center gap-3">
                  <span className="grid size-10 shrink-0 place-items-center rounded-full bg-control">
                    <Icon size={18} aria-hidden />
                  </span>
                  <span className="flex min-w-0 flex-col">
                    <span className="text-body-sm">{t(`icons.${key}`)}</span>
                    <code className="truncate text-caption text-fg-muted">{kebab(Icon.displayName)}</code>
                  </span>
                </li>
              );
            })}
          </ul>
          <div className="flex flex-wrap items-end gap-6 border-t border-separator pt-5">
            {[13, 16, 18, 22].map((size) => (
              <span key={size} className="flex flex-col items-center gap-2">
                <appIcons.documents size={size} aria-hidden />
                <code className="text-caption text-fg-muted">{size}</code>
              </span>
            ))}
            <p className="text-caption text-fg-muted">{t("iconSizes")}</p>
          </div>
        </Card>
      </Section>

      {/* Components */}
      <Section id="components" title={t("sections.components.title")} description={t("sections.components.description")}>
        <div className="gap-4 lg:columns-2 [&>*]:mb-3 [&>*]:break-inside-avoid sm:[&>*]:mb-4">
          <Demo title={t("components.buttons.title")} spec={t("components.buttons.spec")}>
            <div className="flex flex-wrap gap-2">
              <Button>{t("components.buttons.primary")}</Button>
              <Button variant="secondary">{t("components.buttons.secondary")}</Button>
              <Button variant="outline">{t("components.buttons.outline")}</Button>
              <Button icon={ArrowRight} iconPosition="end">
                {t("components.buttons.withIcon")}
              </Button>
              <Button disabled>{t("components.buttons.disabled")}</Button>
            </div>
            <div className="flex flex-wrap items-center gap-2 rounded-lg bg-inset p-3">
              <Button variant="secondary" on="inset">
                {t("components.buttons.onInset")}
              </Button>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <Button size="lg" ink icon={ArrowRight} iconPosition="end">
                {t("components.buttons.landing")}
              </Button>
            </div>
          </Demo>

          <Demo title={t("components.iconButtons.title")} spec={t("components.iconButtons.spec")}>
            <div className="flex flex-wrap items-center gap-2">
              <IconButton icon={appIcons.search} label={t("icons.search")} />
              <IconButton icon={appIcons.filters} label={t("icons.filters")} active aria-pressed />
              <IconButton icon={appIcons.notifications} label={t("icons.notifications")} />
              <IconButton icon={appIcons.menu} label={t("icons.menu")} size={44} />
              <IconButton icon={appIcons.send} label={t("icons.send")} size={44} active />
            </div>
          </Demo>

          <Demo title={t("components.inputs.title")} spec={t("components.inputs.spec")}>
            <TextInput
              label={t("components.inputs.businessLabel")}
              placeholder={t("components.inputs.businessPlaceholder")}
            />
            <TextInput
              type="search"
              label={t("components.inputs.searchLabel")}
              hideLabel
              placeholder={t("components.inputs.searchPlaceholder")}
            />
            <Textarea
              label={t("components.inputs.greetingLabel")}
              placeholder={t("components.inputs.greetingPlaceholder")}
              rows={3}
            />
            <TextInput
              label={t("components.inputs.businessLabel")}
              hint={t("components.inputs.businessHint")}
            />
            <Textarea
              label={t("components.inputs.greetingLabel")}
              placeholder={t("components.inputs.greetingPlaceholder")}
              rows={3}
              hint={t("components.inputs.greetingWarning")}
              warning
              counter={t("components.inputs.greetingCount", { count: 0, max: 300 })}
            />
          </Demo>

          <Demo title={t("components.upload.title")} spec={t("components.upload.spec")}>
            <UploadZone
              title={t("components.upload.cta")}
              formats={t("components.upload.formats")}
              usage={0.24}
              usageLabel={t("components.upload.usage", {
                used: format.number(2.4, { maximumFractionDigits: 1 }),
                total: format.number(10),
              })}
              accept=".pdf,.docx,.txt,.md,.csv,.xlsx,.pptx"
            />
            <UploadZone
              title={t("components.upload.cta")}
              formats={t("components.upload.formats")}
              usage={0.24}
              usageLabel={t("components.upload.usage", {
                used: format.number(2.4, { maximumFractionDigits: 1 }),
                total: format.number(10),
              })}
              error={
                <span className="flex flex-col gap-1">
                  <span>{t("components.upload.errorTitle", { file: "carta-2025.jpg" })}</span>
                  <span className="text-caption text-fg-muted">{t("components.upload.formats")}</span>
                </span>
              }
            />
          </Demo>

          <Demo title={t("components.chat.title")} spec={t("components.chat.spec")}>
            <div className="flex flex-col gap-3">
              <CustomerBubble>{t("components.chat.question")}</CustomerBubble>
              <BotBubble>
                <p>{t("components.chat.answer")}</p>
                <div className="flex flex-wrap gap-1.5">
                  <SourceChip file="menu-la-terraza.pdf" location={t("components.chat.page", { n: 3 })} />
                  <SourceChip file="horarios.xlsx" location={t("components.chat.row", { n: 12 })} />
                </div>
              </BotBubble>
              <CitedPassage>
                {t.rich("components.chat.passage", { mark: (chunks) => <mark>{chunks}</mark> })}
              </CitedPassage>
              <CustomerBubble>{t("components.chat.offTopic")}</CustomerBubble>
              <BotBubble tone="refusal">
                <p>{t("components.chat.refusal")}</p>
              </BotBubble>
              <BotBubble tone="invented">
                <p>{t("components.chat.invented")}</p>
                <p className="text-caption text-fg-muted">{t("components.chat.inventedNote")}</p>
              </BotBubble>
              <SuggestedQuestions
                label={t("components.chat.suggestedLabel")}
                questions={[
                  t("components.chat.suggested1"),
                  t("components.chat.suggested2"),
                  t("components.chat.suggested3"),
                  t("components.chat.suggested4"),
                ]}
              />
            </div>
          </Demo>

          <Demo title={t("components.status.title")} spec={t("components.status.spec")}>
            <div className="flex flex-wrap gap-2">
              <StatusBadge status="ready">{t("components.status.ready")}</StatusBadge>
              <StatusBadge status="processing">{t("components.status.processing")}</StatusBadge>
              <StatusBadge status="warning">{t("components.status.warning")}</StatusBadge>
              <StatusBadge status="error">{t("components.status.error")}</StatusBadge>
            </div>
          </Demo>

          <Demo title={t("components.segmented.title")} spec={t("components.segmented.spec")}>
            <SegmentedControl
              label={t("components.segmented.label")}
              defaultValue="with"
              options={[
                { value: "with", label: t("components.segmented.with") },
                { value: "without", label: t("components.segmented.without") },
              ]}
            />
          </Demo>

          <Demo title={t("components.toggle.title")} spec={t("components.toggle.spec")}>
            <div className="flex flex-col gap-3">
              <Toggle label={t("components.toggle.sources")} defaultChecked />
              <Toggle label={t("components.toggle.emails")} />
            </div>
          </Demo>

          <Demo title={t("components.toast.title")} spec={t("components.toast.spec")}>
            <ToastDemo />
          </Demo>

          <Demo title={t("components.emptyState.title")} spec={t("components.emptyState.spec")}>
            <EmptyState
              message={t("components.emptyState.message")}
              action={<Button icon={appIcons.upload}>{t("components.emptyState.action")}</Button>}
            />
          </Demo>

          <Demo title={t("components.skeleton.title")} spec={t("components.skeleton.spec")}>
            <div className="flex flex-col gap-4" aria-busy>
              {[0, 1, 2].map((row) => (
                <div key={row} className="flex items-center gap-3">
                  <Skeleton className="size-10" />
                  <div className="flex flex-1 flex-col gap-2">
                    <Skeleton className="h-3.5 w-3/5" />
                    <Skeleton className="h-3 w-2/5" />
                  </div>
                  <Skeleton className="h-7 w-20" />
                </div>
              ))}
            </div>
          </Demo>

          <Demo title={t("components.sideMenu.title")} spec={t("components.sideMenu.spec")}>
            <SideMenuDemo />
          </Demo>
        </div>

        <div className="grid gap-3 sm:gap-4 lg:grid-cols-3">
          <Card className="flex flex-col gap-2">
            <h3 className="text-card-title">{t("components.cards.whiteTitle")}</h3>
            <p className="text-body-sm text-fg-muted">{t("components.cards.whiteBody")}</p>
          </Card>
          <Card tone="dark" className="flex flex-col gap-2">
            <span className="text-label text-on-inverse/60">{t("components.cards.darkLabel")}</span>
            <span className="text-kpi-hero tabular-nums">{format.number(1284)}</span>
            <span className="text-caption text-on-inverse/60">{t("components.cards.darkBody")}</span>
          </Card>
          <Card tone="lime" className="flex flex-col gap-3">
            <h3 className="text-card-title">{t("components.cards.limeTitle")}</h3>
            <Textarea
              label={t("components.cards.limeLabel")}
              placeholder={t("components.cards.limePlaceholder")}
              rows={2}
              onLime
            />
          </Card>
        </div>
        <p className="text-caption text-fg-muted">{t("components.cards.rule")}</p>
      </Section>

      {/* Charts and figures, in both themes */}
      <Section id="charts" title={t("sections.charts.title")} description={t("sections.charts.description")}>
        <div className="flex flex-col gap-3 sm:gap-4">
          {(["light", "dark"] as const).map((theme) => (
            <div
              key={theme}
              data-theme={theme}
              className="flex min-w-0 flex-col gap-3 rounded-2xl bg-canvas p-4 text-fg outline-1 -outline-offset-1 outline-fg/10 sm:gap-4 sm:p-5"
            >
              <span className="text-label text-fg-muted">{t(`theme.${theme}`)}</span>
              <ChartsSample />
            </div>
          ))}
        </div>
      </Section>
    </main>
  );
}

// The KPI row, the bar chart and the progress bar, as the dashboard uses them.
function ChartsSample() {
  const t = useTranslations("DesignSystem.charts");
  const format = useFormatter();
  const total = chartDays.reduce((sum, value) => sum + value, 0);
  const today = chartDays.length - 1;
  const day = (index: number) =>
    format.dateTime(new Date(Date.UTC(2026, 10, 15 + index)), {
      day: "numeric",
      month: "short",
      timeZone: "UTC",
    });

  return (
    <>
      <KpiRow>
        <Kpi
          tone="dark"
          label={t("storage")}
          value={t.rich("storageValue", {
            value: format.number(2.4, { maximumFractionDigits: 1 }),
            unit: (chunks) => <span className="ml-1.5 text-unit">{chunks}</span>,
          })}
          caption={t("storageOf", { limit: format.number(10) })}
          footer={<ProgressBar value={0.24} on="dark" />}
        />
        <Kpi
          label={t("answered")}
          value={format.number(142)}
          caption={t("answeredShare", { share: 0.78 })}
        />
        <Kpi label={t("notDocumented")} value={format.number(23)} caption={t("notDocumentedCaption")} />
      </KpiRow>
      <Card className="flex flex-col gap-3.5">
        <div className="flex flex-col gap-0.5">
          <h3 className="text-card-title">{t("barTitle")}</h3>
          <p className="text-caption text-fg-muted">{t("barSpec")}</p>
        </div>
        <BarChart
          label={t("barLabel", { count: total, days: chartDays.length })}
          bars={chartDays.map((value, index) => ({
            key: String(index),
            value,
            isHighlighted: index === today,
          }))}
          highlightTag={<ValueTag>{format.number(chartDays[today] ?? 0)}</ValueTag>}
          ticks={[day(0), day(Math.floor(today / 2)), t("today")]}
        />
      </Card>
      <Card className="flex flex-col gap-4">
        <div className="flex flex-col gap-0.5">
          <h3 className="text-card-title">{t("progressTitle")}</h3>
          <p className="text-caption text-fg-muted">{t("progressSpec")}</p>
        </div>
        <div className="flex flex-col gap-2 rounded-lg bg-inset p-3">
          <span className="text-caption text-fg-muted">
            {t("progressUsage", {
              used: format.number(6.4, { maximumFractionDigits: 1 }),
              total: format.number(10),
            })}
          </span>
          <ProgressBar value={0.64} />
        </div>
        <div className="flex flex-col gap-2 rounded-lg bg-control p-3">
          <span className="text-caption text-fg-muted">{t("progressCited")}</span>
          <ProgressBar value={0.82} tone="fg" />
          <span className="text-caption text-fg-muted">{t("progressOther")}</span>
          <ProgressBar value={0.41} tone="neutral" />
        </div>
      </Card>
    </>
  );
}

// "CircleQuestionMark" → "circle-question-mark", the name on lucide.dev.
function kebab(name = "") {
  return name.replace(/([a-z0-9])([A-Z])/g, "$1-$2").toLowerCase();
}

function Section({
  id,
  title,
  description,
  children,
}: {
  id: string;
  title: string;
  description: string;
  children: ReactNode;
}) {
  return (
    <section id={id} aria-labelledby={`${id}-title`} className="flex scroll-mt-8 flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h2 id={`${id}-title`} className="text-title">
          {title}
        </h2>
        <p className="max-w-2xl text-body-sm text-fg-muted">{description}</p>
      </div>
      {children}
    </section>
  );
}

function Demo({
  title,
  spec,
  children,
}: {
  title: string;
  spec: string;
  children: ReactNode;
}) {
  return (
    <Card className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h3 className="text-card-title">{title}</h3>
        <p className="text-caption text-fg-muted">{spec}</p>
      </div>
      {children}
    </Card>
  );
}
