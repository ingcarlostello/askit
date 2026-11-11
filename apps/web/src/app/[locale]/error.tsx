"use client";

import * as Sentry from "@sentry/nextjs";
import { useTranslations } from "next-intl";
import { useEffect } from "react";
import { StatusScreen } from "@/components/StatusScreen";
import { appIcons, Button, buttonStyles } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { isFromServer } from "@/lib/monitoring.helpers";

// Any page that broke where it couldn't say so itself (rules, 15): what
// happened in plain words, and a way to try again or start over.
export default function ErrorPage({ error, retry }: { error: unknown; retry: () => void }) {
  const t = useTranslations("errorPages.error");

  // An effect: reporting is a side effect, and only the browser has this error.
  useEffect(() => {
    if (!isFromServer(error)) Sentry.captureException(error);
  }, [error]);

  return (
    <StatusScreen
      title={t("title")}
      detail={t("detail")}
      actions={
        <>
          <Button icon={appIcons.replace} onClick={retry}>
            {t("retry")}
          </Button>
          <Link href="/" className={buttonStyles({ variant: "secondary" })}>
            {t("home")}
          </Link>
        </>
      }
    />
  );
}
