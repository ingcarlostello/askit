import { readableOn } from "@/utils/color.utils";
import { LOADER_MESSAGES, WIDGET_KEY_PATTERN, WIDGET_MESSAGE_SOURCE } from "../widget.constants";
import type { BubbleConfig } from "../widget.types";
import { ICON_PATHS, LOADER_COLORS, READY_TIMEOUT_MS } from "./loader.constants";
import { bubbleConfig, configUrl, isSmallScreen, loaderLocale, windowMessage, windowUrl } from "./loader.helpers";
import { LOADER_STYLES } from "./loader.styles";

type Widget = { base: string; key: string; locale: string; config: BubbleConfig };

const SVG_NS = "http://www.w3.org/2000/svg";

function setAttributes(node: Element, attributes: Record<string, string>) {
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
}

function icon(path: string, size: number): SVGSVGElement {
  const svg = document.createElementNS(SVG_NS, "svg");
  setAttributes(svg, { width: `${size}`, height: `${size}`, viewBox: "0 0 24 24", "aria-hidden": "true" });
  const shape = document.createElementNS(SVG_NS, "path");
  setAttributes(shape, {
    d: path,
    fill: "none",
    stroke: "currentColor",
    "stroke-width": "2",
    "stroke-linecap": "round",
    "stroke-linejoin": "round",
  });
  svg.append(shape);
  return svg;
}

// Text always as text: nothing from askit.site's answer is read as HTML.
function element<K extends keyof HTMLElementTagNameMap>(tag: K, className: string, text?: string) {
  const node = document.createElement(tag);
  node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// A constructed stylesheet, which a site's own Content-Security-Policy
// (style-src) doesn't block, so the owner only allows askit.site in
// script-src, connect-src and frame-src (plan, 8.3h).
function applyStyles(root: ShadowRoot) {
  try {
    const sheet = new CSSStyleSheet();
    sheet.replaceSync(LOADER_STYLES);
    root.adoptedStyleSheets = [sheet];
  } catch {
    // A browser without constructed stylesheets gets a <style>, which a
    // strict style-src would block.
    root.append(element("style", "", LOADER_STYLES));
  }
}

// The bubble on the business's site, and on its first click the window, in a
// closed shadow root (design 2f). The window tells the loader when it loaded,
// when the visitor closed it and when a reply arrived (plan, 8.3f2).
function mount({ base, key, locale, config }: Widget) {
  const { texts } = config;
  const host = element("div", "");
  host.dataset.askitWidget = "";
  const root = host.attachShadow({ mode: "closed" });
  const widget = element("div", `widget ${config.position}`);
  widget.style.setProperty("--askit-color", config.color);
  widget.style.setProperty(
    "--askit-on-color",
    readableOn(config.color) === "black" ? LOADER_COLORS.black : LOADER_COLORS.white,
  );

  const bubble = element("button", "bubble");
  bubble.type = "button";
  const dot = element("span", "dot");
  dot.setAttribute("aria-hidden", "true");
  const frame = element("div", "window");
  const failed = element("div", "failed");
  failed.setAttribute("role", "alert");
  const failedDot = element("span", "failed-dot");
  failedDot.setAttribute("aria-hidden", "true");
  const failedBody = element("div", "");
  failedBody.append(element("p", "failed-title", texts.failedTitle), element("p", "failed-detail", texts.failedDetail));
  const failedText = element("div", "failed-text");
  failedText.append(failedDot, failedBody);
  const dismiss = element("button", "action", texts.dismiss);
  dismiss.type = "button";
  const retry = element("button", "action primary");
  retry.type = "button";
  retry.append(icon(ICON_PATHS.retry, 16), texts.retry);
  const actions = element("div", "actions");
  actions.append(dismiss, retry);
  failed.append(failedText, actions);
  widget.append(bubble, frame, failed);
  applyStyles(root);
  root.append(widget);
  document.body.append(host);

  const state = { isOpen: false, isReady: false, hasUnread: false, hasFailed: false };
  let iframe: HTMLIFrameElement | null = null;
  let readyTimer: number | undefined;

  // On a phone the window covers what the keyboard leaves in view, so the
  // question box sits right above it (design 2f).
  function fitToViewport() {
    const viewport = window.visualViewport;
    if (state.isOpen && viewport && isSmallScreen(window.innerWidth)) {
      frame.style.top = `${viewport.offsetTop}px`;
      frame.style.height = `${viewport.height}px`;
    } else {
      frame.style.removeProperty("top");
      frame.style.removeProperty("height");
    }
  }

  function render() {
    widget.classList.toggle("open", state.isOpen);
    bubble.replaceChildren(icon(state.isOpen ? ICON_PATHS.chevron : ICON_PATHS.chat, 26), dot);
    bubble.setAttribute("aria-expanded", `${state.isOpen}`);
    bubble.setAttribute("aria-label", state.isOpen ? texts.close : state.hasUnread ? texts.openUnread : texts.open);
    dot.hidden = !state.hasUnread || state.isOpen;
    frame.hidden = !state.isOpen;
    failed.hidden = !state.hasFailed;
    fitToViewport();
  }

  // Only to askit.site's window, never with what was asked or answered.
  function post(type: (typeof LOADER_MESSAGES)[number]) {
    iframe?.contentWindow?.postMessage({ source: WIDGET_MESSAGE_SOURCE, type }, base);
  }

  function focusWindow() {
    iframe?.focus();
    post("open");
  }

  // The window didn't say it loaded in time: refused, offline, or askit.site down.
  function failToOpen() {
    iframe?.remove();
    iframe = null;
    Object.assign(state, { isOpen: false, isReady: false, hasFailed: true });
    render();
  }

  function open() {
    if (iframe === null) {
      iframe = element("iframe", "");
      iframe.title = texts.window;
      iframe.src = windowUrl(base, locale, key, location.origin);
      frame.replaceChildren(iframe);
      readyTimer = window.setTimeout(failToOpen, READY_TIMEOUT_MS);
    }
    Object.assign(state, { isOpen: true, hasUnread: false, hasFailed: false });
    render();
    if (state.isReady) focusWindow();
  }

  function close() {
    state.isOpen = false;
    render();
    bubble.focus();
  }

  function receive(event: MessageEvent) {
    if (iframe === null || event.source !== iframe.contentWindow || event.origin !== base) return;
    const type = windowMessage(event.data);
    if (type === "ready") {
      window.clearTimeout(readyTimer);
      state.isReady = true;
      if (state.isOpen) focusWindow();
    } else if (type === "close") {
      close();
    } else if (type === "unread" && !state.isOpen) {
      state.hasUnread = true;
      render();
    }
  }

  bubble.addEventListener("click", () => (state.isOpen ? close() : open()));
  retry.addEventListener("click", open);
  dismiss.addEventListener("click", () => {
    state.hasFailed = false;
    render();
    bubble.focus();
  });
  window.addEventListener("message", receive);
  window.visualViewport?.addEventListener("resize", fitToViewport);
  window.visualViewport?.addEventListener("scroll", fitToViewport);
  render();
}

// askit.site/widget.js (plan, 8.3g; ADR 0009), from the owner's snippet:
// <script src="https://askit.site/widget.js" data-key="pk_…" async>. Before
// any bubble, askit.site confirms this site is on the business's list, by the
// Origin the browser sends. Otherwise nothing shows, and the page goes on as
// it was.
function start(script: HTMLScriptElement) {
  const key = script.dataset.key ?? "";
  if (!WIDGET_KEY_PATTERN.test(key) || !script.src) return;
  const base = new URL(script.src).origin;
  const locale = loaderLocale(navigator.languages);
  fetch(configUrl(base, key, locale), { credentials: "omit" })
    .then((response) => (response.ok ? response.json() : null))
    .then((data: unknown) => {
      const config = bubbleConfig(data);
      if (config === null) return;
      const widget = { base, key, locale, config };
      if (document.body) mount(widget);
      else document.addEventListener("DOMContentLoaded", () => mount(widget), { once: true });
    })
    // askit.site out of reach: no bubble, and nothing else on the page changes.
    .catch(() => undefined);
}

const script = document.currentScript;
if (script instanceof HTMLScriptElement && document.querySelector("[data-askit-widget]") === null) {
  start(script);
}
