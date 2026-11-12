import type { ReactNode } from "react";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { Card } from "@/components/ui";
import { Link } from "@/i18n/navigation";

// A page that only says what happened, the 404 and the error page: the logo
// back to the start, and a card with what happened and what to do.
export function StatusScreen({
  title,
  detail,
  actions,
}: {
  title: string;
  detail: string;
  actions: ReactNode;
}) {
  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-6 px-4 py-12">
      <Link href="/" className="rounded-full">
        <AskitLogo title="Askit" className="h-8" />
      </Link>
      <Card className="flex w-full max-w-110 flex-col items-center gap-4 text-center">
        <div aria-hidden className="h-20 w-full rounded-md bg-hatch opacity-50" />
        <h1 className="text-card-title">{title}</h1>
        <p className="text-body-sm text-fg-muted">{detail}</p>
        <div className="flex flex-wrap justify-center gap-2">{actions}</div>
      </Card>
    </main>
  );
}
