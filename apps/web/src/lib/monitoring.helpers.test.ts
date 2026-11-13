import type { ErrorEvent } from "@sentry/nextjs";
import { describe, expect, it } from "vitest";
import { isFromServer, scrubBreadcrumb, scrubEvent } from "./monitoring.helpers";

const QUESTION = "¿Tienen parqueadero?";

describe("scrubEvent", () => {
  it("keeps where the error happened and drops what was sent", () => {
    const event: ErrorEvent = {
      type: undefined,
      request: {
        method: "GET",
        url: "https://askit.site/es/demo/la-terraza?q=hola",
        query_string: "q=hola",
        headers: { cookie: "__session=secret" },
        cookies: { __session: "secret" },
        data: { question: QUESTION },
      },
      user: { ip_address: "203.0.113.7" },
      extra: { question: QUESTION },
      exception: { values: [{ type: "Error", value: `Hydration failed: ${QUESTION}` }] },
    };

    const scrubbed = scrubEvent(event);

    expect(scrubbed.request).toEqual({ method: "GET", url: "https://askit.site/es/demo/la-terraza" });
    expect(scrubbed.user).toBeUndefined();
    expect(scrubbed.extra).toBeUndefined();
    expect(scrubbed.exception?.values).toEqual([{ type: "Error", value: "" }]);
  });

  it("drops the text of something thrown that isn't an Error", () => {
    // Sentry copies a thrown string into the event's message, not its exception.
    const event: ErrorEvent = {
      type: undefined,
      message: QUESTION,
      logentry: { message: QUESTION, params: [] },
    };

    const scrubbed = scrubEvent(event);

    expect(scrubbed.message).toBeUndefined();
    expect(scrubbed.logentry).toBeUndefined();
  });
});

describe("scrubBreadcrumb", () => {
  it("drops what the page logged to the console", () => {
    expect(scrubBreadcrumb({ category: "console", message: QUESTION })).toBeNull();
  });

  it("drops a click, which quotes the element's label", () => {
    // Documents' buttons are labeled with the file's name.
    const click = { category: "ui.click", message: 'button[aria-label="Delete contract.pdf"]' };

    expect(scrubBreadcrumb(click)).toBeNull();
    expect(scrubBreadcrumb({ category: "ui.input", message: "input.text-body" })).toBeNull();
  });

  it("keeps a navigation's addresses without their queries", () => {
    const breadcrumb = { category: "navigation", data: { from: "/es/demo", to: "/es/demo/la-terraza?q=hola" } };

    expect(scrubBreadcrumb(breadcrumb)).toEqual({
      category: "navigation",
      data: { from: "/es/demo", to: "/es/demo/la-terraza" },
    });
  });

  it("keeps only a request's method, address and status", () => {
    const breadcrumb = {
      category: "fetch",
      data: { method: "POST", url: "https://api.askit.site/chat/demo?x=1", status_code: 500, body: QUESTION },
    };

    expect(scrubBreadcrumb(breadcrumb)?.data).toEqual({
      method: "POST",
      url: "https://api.askit.site/chat/demo",
      status_code: 500,
    });
  });
});

describe("isFromServer", () => {
  it("knows a server error by its digest", () => {
    expect(isFromServer(Object.assign(new Error("hidden"), { digest: "123" }))).toBe(true);
  });

  it.each([["a browser error", new Error("boom")], ["something thrown that isn't an Error", "boom"]])(
    "takes %s as the browser's",
    (_name, error) => {
      expect(isFromServer(error)).toBe(false);
    },
  );
});
