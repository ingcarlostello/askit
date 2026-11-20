import { LOADER_COLORS as C, LOADER_Z_INDEX, SMALL_SCREEN_MAX_WIDTH } from "./loader.constants";

const SHADOW = "0 16px 48px rgb(0 0 0 / 0.18)";

// The loader's styles, inside its shadow root, so the host page's styles never
// reach the bubble, the window or the card, nor theirs the page (design 2f).
// --askit-color and --askit-on-color hold the business's color and its icon's.
export const LOADER_STYLES = `
:host { all: initial; }
* { box-sizing: border-box; }
[hidden] { display: none !important; }
.widget {
  color: ${C.fg};
  font: 400 14px/20px ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
}
.bubble {
  position: fixed; bottom: 24px; right: 24px; z-index: ${LOADER_Z_INDEX};
  display: grid; place-items: center; width: 56px; height: 56px; padding: 0;
  border: 0; border-radius: 9999px; cursor: pointer;
  background: var(--askit-color); color: var(--askit-on-color);
  box-shadow: 0 8px 24px rgb(0 0 0 / 0.18);
}
.bubble:focus-visible, .action:focus-visible { outline: 2px solid ${C.fg}; outline-offset: 3px; }
.dot {
  position: absolute; top: 2px; right: 2px; width: 12px; height: 12px;
  border: 2px solid ${C.card}; border-radius: 9999px; background: ${C.danger};
}
.window {
  position: fixed; bottom: 96px; right: 24px; z-index: ${LOADER_Z_INDEX};
  width: 380px; height: 640px; max-height: calc(100vh - 120px);
  overflow: hidden; border-radius: 24px; background: ${C.card}; box-shadow: ${SHADOW};
}
.window iframe { display: block; width: 100%; height: 100%; border: 0; }
.failed {
  position: fixed; bottom: 96px; right: 24px; z-index: ${LOADER_Z_INDEX};
  display: flex; flex-direction: column; gap: 12px; width: 300px; padding: 16px;
  border-radius: 20px; background: ${C.card}; box-shadow: ${SHADOW};
}
.failed-text { display: flex; align-items: flex-start; gap: 10px; }
.failed-dot { flex: none; width: 8px; height: 8px; margin-top: 6px; border-radius: 9999px; background: ${C.danger}; }
.failed-title { margin: 0; font-weight: 500; }
.failed-detail { margin: 4px 0 0; color: ${C.fgMuted}; font-size: 13px; line-height: 18px; }
.actions { display: flex; justify-content: flex-end; gap: 8px; }
.action {
  display: inline-flex; align-items: center; gap: 8px; height: 40px; padding: 0 16px;
  border: 0; border-radius: 9999px; cursor: pointer; font: inherit;
  background: ${C.control}; color: ${C.fg};
}
.action.primary { background: ${C.inverse}; color: ${C.white}; }
.left .bubble, .left .window, .left .failed { right: auto; left: 24px; }
@media (max-width: ${SMALL_SCREEN_MAX_WIDTH}px) {
  .bubble { bottom: 16px; right: 16px; }
  .open .bubble { display: none; }
  .window { inset: 0; width: 100%; height: 100%; max-height: none; border-radius: 0; box-shadow: none; }
  .failed { bottom: 88px; right: 16px; max-width: calc(100vw - 32px); }
  .action { height: 44px; }
  .left .bubble, .left .failed { left: 16px; }
  .left .window { left: 0; }
}
@media (prefers-reduced-motion: no-preference) {
  .bubble { transition: transform 120ms ease-out; }
  .bubble:active { transform: scale(0.96); }
}
`;
