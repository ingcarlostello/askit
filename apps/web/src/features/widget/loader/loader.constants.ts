// askit.site/widget.js runs on businesses' own sites, without the app's
// design tokens (rules 13): these copy the few it needs from globals.css.
export const LOADER_COLORS = {
  card: "#ffffff", // --color-card, light
  control: "#f2f2f2", // --color-control, light
  inverse: "#262626", // --color-inverse, light
  fg: "#1c1c1c", // --color-fg, light
  fgMuted: "#5e5e5e", // --color-fg-muted, light
  danger: "#e5484d", // --color-danger
  black: "#000000", // --color-black
  white: "#ffffff", // --color-white
} as const;

// The app's languages (src/i18n/routing.ts, which the loader can't import
// without next-intl); loader.helpers.test.ts checks they match.
export const LOADER_LOCALES = ["en", "es"] as const;

// How long the window may take to say it loaded (plan, 8.3g): a database
// waking takes about 1.2 s (v112). Past it, the loader offers to try again.
export const READY_TIMEOUT_MS = 10_000;

// Up to this width the window fills the screen and the bubble hides (design
// 2f): the app's sm breakpoint, 640 px, less one.
export const SMALL_SCREEN_MAX_WIDTH = 639;

// Above the host page, as far as it goes.
export const LOADER_Z_INDEX = 2147483000;

// Lucide's paths (message-circle, chevron-down, refresh-cw), drawn without
// the app's icon set.
export const ICON_PATHS = {
  chat: "M7.9 20A9 9 0 1 0 4 16.1L2 22Z",
  chevron: "m6 9 6 6 6-6",
  retry: "M3 12a9 9 0 0 1 15-6.7L21 8 M21 3v5h-5 M21 12a9 9 0 0 1-15 6.7L3 16 M8 16H3v5",
} as const;
