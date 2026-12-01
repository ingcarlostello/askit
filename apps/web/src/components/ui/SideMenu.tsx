"use client";

import type { LucideIcon } from "lucide-react";
import { X } from "lucide-react";
import { useEffect, useRef, type ReactNode } from "react";
import { cx } from "@/lib/cx";
import { IconButton } from "./IconButton";

export type SideMenuItem = {
  /** Null while the page doesn't exist yet: the row is shown with its hint. */
  href: string | null;
  label: string;
  icon: LucideIcon;
  active?: boolean;
  /** Why a row has no link, e.g. "Coming soon", or a note on a link, e.g. "Locked". */
  hint?: string;
};

type SideMenuProps = {
  open: boolean;
  onClose: () => void;
  label: string;
  closeLabel: string;
  items: SideMenuItem[];
  /** Logo or anything above the list. */
  header?: ReactNode;
  /** Anything kept at the bottom, below the divider and above footerItem (e.g. settings). */
  footer?: ReactNode;
  /** A row kept at the bottom, below a divider (e.g. Support). */
  footerItem?: SideMenuItem;
};

// A long label wraps and the row grows; icons and hints keep their size.
const ROW = "flex min-h-11 items-center gap-3 rounded-full px-4 py-2 text-body-sm";

function MenuRow({ item, onClose }: { item: SideMenuItem; onClose: () => void }) {
  const { href, label, icon: Icon, active, hint } = item;
  if (href === null) {
    return (
      <span aria-disabled className={cx(ROW, "text-fg-muted")}>
        <Icon size={18} aria-hidden className="shrink-0" />
        {label}
        {hint && <span className="ml-auto shrink-0 text-caption">{hint}</span>}
      </span>
    );
  }
  return (
    <a
      href={href}
      aria-current={active ? "page" : undefined}
      onClick={onClose}
      className={cx(
        ROW,
        "text-fg transition-colors duration-120 hover:bg-control aria-[current=page]:bg-lime-pale",
      )}
    >
      <Icon size={18} aria-hidden className="shrink-0" />
      {label}
      {hint && <span className="ml-auto shrink-0 text-caption text-fg-muted">{hint}</span>}
    </a>
  );
}

// Side menu: 300px card-colored sheet from the left over a dimmed page.
// A native modal <dialog> handles focus, Escape and inert background.
export function SideMenu({
  open,
  onClose,
  label,
  closeLabel,
  items,
  header,
  footer,
  footerItem,
}: SideMenuProps) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) dialog.showModal();
    if (!open && dialog.open) dialog.close();
    // A page left behind, which React keeps hidden (a change of language from
    // the menu), mustn't keep its modal: it would make the new page inert.
    return () => {
      if (dialog.open) dialog.close();
    };
  }, [open]);

  return (
    <dialog
      ref={ref}
      aria-label={label}
      onClose={onClose}
      onClick={(e) => {
        // A click on the backdrop lands on the dialog element itself.
        if (e.target === e.currentTarget) onClose();
      }}
      className="m-0 h-dvh max-h-dvh w-[300px] max-w-[calc(100vw-48px)] rounded-[0_24px_24px_0] bg-card p-0 text-fg shadow-popover backdrop:bg-scrim"
    >
      <div className="flex h-full flex-col gap-4 p-4">
        <div className="flex items-center justify-between gap-3">
          {header}
          <IconButton
            icon={X}
            label={closeLabel}
            size={44}
            onClick={onClose}
            className="ml-auto"
          />
        </div>
        <nav className="flex flex-1 flex-col">
          <ul className="flex flex-col gap-1">
            {items.map((item) => (
              <li key={item.label}>
                <MenuRow item={item} onClose={onClose} />
              </li>
            ))}
          </ul>
          {(footer || footerItem) && (
            <div className="mt-auto flex flex-col gap-2 border-t border-separator pt-2">
              {footer}
              {footerItem && <MenuRow item={footerItem} onClose={onClose} />}
            </div>
          )}
        </nav>
      </div>
    </dialog>
  );
}
