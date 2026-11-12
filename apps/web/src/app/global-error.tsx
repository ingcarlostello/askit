"use client";

import * as Sentry from "@sentry/nextjs";
import { useEffect } from "react";
import { isFromServer } from "@/lib/monitoring.helpers";
import "./globals.css";

// The one exception to keeping texts in messages/*.json (rules, 12): this page
// replaces the root layout when it breaks, so neither the messages nor the
// page's language are there. It says the same in both languages.
const TEXTS = {
  en: {
    title: "Something went wrong",
    detail: "It’s on our side, and we’ve been notified. Try again in a moment.",
    retry: "Try again",
  },
  es: {
    title: "Algo salió mal",
    detail: "Es de nuestro lado y ya nos avisaron. Vuelve a intentarlo en un momento.",
    retry: "Reintentar",
  },
} as const;

export default function GlobalError({ error, retry }: { error: unknown; retry: () => void }) {
  // An effect: reporting is a side effect. A server error was already reported
  // there (instrumentation.ts), as in [locale]/error.tsx.
  useEffect(() => {
    if (!isFromServer(error)) Sentry.captureException(error);
  }, [error]);

  return (
    <html lang="en">
      <body className="flex min-h-dvh flex-col items-center justify-center gap-6 bg-canvas px-4 py-12 text-center text-body text-fg">
        <main className="flex w-full max-w-110 flex-col items-center gap-4 rounded-xl bg-card p-6">
          {(["en", "es"] as const).map((locale) => (
            <div key={locale} lang={locale} className="flex flex-col gap-1">
              <h1 className="text-card-title">{TEXTS[locale].title}</h1>
              <p className="text-body-sm text-fg-muted">{TEXTS[locale].detail}</p>
            </div>
          ))}
          <button
            type="button"
            onClick={retry}
            className="h-11 cursor-pointer rounded-full bg-inverse px-5 text-body-sm text-on-inverse"
          >
            {TEXTS.en.retry} · <span lang="es">{TEXTS.es.retry}</span>
          </button>
        </main>
      </body>
    </html>
  );
}
