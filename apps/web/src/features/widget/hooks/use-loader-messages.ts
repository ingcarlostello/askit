"use client";

import { useEffect, useEffectEvent } from "react";
import { WIDGET_MESSAGE_SOURCE } from "../widget.constants";
import { loaderMessageSchema } from "../widget.schemas";
import type { WindowMessage } from "../widget.types";

// To the page around the window, only on `site`: a page on any other origin
// never gets it, even if it frames the window.
function postToLoader(site: string, type: WindowMessage) {
  if (window.parent !== window) window.parent.postMessage({ source: WIDGET_MESSAGE_SOURCE, type }, site);
}

// A widget's window's messages with its loader (plan, 8.3f2), with the page
// on `site`, the origin the proxy checked: the window says it loaded, and
// hears when the loader opens it again. An effect: the page around the frame
// exists only in the browser.
export function useLoaderMessages(site: string, onOpen: () => void) {
  const open = useEffectEvent(onOpen);

  useEffect(() => {
    if (window.parent === window) return;
    function receive(event: MessageEvent) {
      if (event.source !== window.parent || event.origin !== site) return;
      if (loaderMessageSchema.safeParse(event.data).success) open();
    }
    window.addEventListener("message", receive);
    postToLoader(site, "ready");
    return () => window.removeEventListener("message", receive);
  }, [site]);

  return {
    close: () => postToLoader(site, "close"),
    reply: () => postToLoader(site, "unread"),
  };
}
