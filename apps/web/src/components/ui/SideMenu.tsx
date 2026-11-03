"use client";

import type { LucideIcon } from "lucide-react";
import { X } from "lucide-react";
import { useEffect, useRef, type ReactNode } from "react";
import { IconButton } from "./IconButton";

export type SideMenuItem = {
  href: string;
  label: string;
  icon: LucideIcon;
  active?: boolean;
};

type SideMenuProps = {
  open: boolean;
  onClose: () => void;
  label: string;
  closeLabel: string;
  items: SideMenuItem[];
  /** Logo or anything above the list. */
  header?: ReactNode;
};

// Mobile and tablet menu: 300px card-colored sheet from the left over a dimmed page.
// A native modal <dialog> handles focus, Escape and inert background.
export function SideMenu({
  open,
  onClose,
  label,
  closeLabel,
  items,
  header,
}: SideMenuProps) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) dialog.showModal();
    if (!open && dialog.open) dialog.close();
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
        <nav>
          <ul className="flex flex-col gap-1">
            {items.map(({ href, label, icon: Icon, active }) => (
              <li key={href}>
                <a
                  href={href}
                  aria-current={active ? "page" : undefined}
                  onClick={onClose}
                  className="flex h-11 items-center gap-3 rounded-full px-4 text-body-sm text-fg transition-colors duration-120 hover:bg-control aria-[current=page]:bg-lime-pale"
                >
                  <Icon size={18} aria-hidden />
                  {label}
                </a>
              </li>
            ))}
          </ul>
        </nav>
      </div>
    </dialog>
  );
}
