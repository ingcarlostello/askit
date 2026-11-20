import { useTranslations } from "next-intl";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";

// "Powered by askit" (design 2e): in the question box's bar on a phone, at the
// page's end from a tablet up and on the pages without a chat. Askit opens in
// a new tab: the chat stays, and inside a widget's frame the landing couldn't
// show at all (its frame-ancestors is 'self').
export function PoweredBy({ className }: { className?: string }) {
  const t = useTranslations("link");

  return (
    <Link
      href="/"
      target="_blank"
      className={cx("mx-auto flex min-h-10 items-center gap-1.5 text-caption text-fg-muted", className)}
    >
      {t("poweredBy")}
      <AskitLogo title="askit" className="h-4" />
    </Link>
  );
}
