import type { LucideIcon } from "lucide-react";
import type { ComponentProps } from "react";
import { cx } from "@/lib/cx";

type IconButtonProps = Omit<ComponentProps<"button">, "children"> & {
  icon: LucideIcon;
  /** Icon-only buttons always need an accessible name. */
  label: string;
  /** 40px by default, 44px on mobile and toolbars. */
  size?: 40 | 44;
  /** Current view or selected filter: inverse circle and icon. */
  active?: boolean;
};

export function IconButton({
  icon: Icon,
  label,
  size = 40,
  active = false,
  className,
  type = "button",
  ...props
}: IconButtonProps) {
  return (
    <button
      type={type}
      aria-label={label}
      title={label}
      className={cx(
        "inline-grid shrink-0 cursor-pointer place-items-center rounded-full transition-colors duration-120 ease-out disabled:pointer-events-none disabled:opacity-40",
        size === 40 ? "size-10" : "size-11",
        active
          ? "bg-inverse text-on-inverse"
          : "bg-control text-fg hover:bg-inset",
        className,
      )}
      {...props}
    >
      <Icon size={18} aria-hidden />
    </button>
  );
}
