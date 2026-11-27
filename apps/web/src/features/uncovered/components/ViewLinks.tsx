import type { ComponentProps, ReactNode } from "react";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";

type ViewLink = { key: string; href: ComponentProps<typeof Link>["href"]; label: ReactNode; isCurrent: boolean };

type ViewLinksProps = {
  label: string;
  links: ViewLink[];
  /** Equal shares on one row, even on a phone; otherwise they wrap. */
  isEqual?: boolean;
  className?: string;
};

// The section's views as links that look like a segmented control (design
// 2h): each one is an address of its own (rules, 11), and works before any
// script loads.
export function ViewLinks({ label, links, isEqual = false, className }: ViewLinksProps) {
  return (
    <nav aria-label={label} className={cx("flex gap-1 rounded-lg bg-inset p-1", !isEqual && "flex-wrap", className)}>
      {links.map((link) => (
        <Link
          key={link.key}
          href={link.href}
          aria-current={link.isCurrent ? "page" : undefined}
          scroll={false}
          className={cx(
            // 44px to touch (rules, 13).
            "inline-flex min-h-11 grow items-center justify-center gap-2 rounded-md text-body-sm whitespace-nowrap transition duration-200 ease-out",
            isEqual ? "min-w-0 basis-0 px-2" : "basis-auto px-4",
            link.isCurrent ? "bg-raised font-medium text-fg shadow-segment" : "text-fg-muted hover:text-fg",
          )}
        >
          {link.label}
        </Link>
      ))}
    </nav>
  );
}
