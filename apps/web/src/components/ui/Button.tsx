import type { LucideIcon } from "lucide-react";
import type { ComponentProps } from "react";
import { cx } from "@/lib/cx";

type ButtonStyle = {
  variant?: "primary" | "secondary" | "outline";
  /** Secondary is the control color on a card and raised (white) on an inset block. */
  on?: "card" | "inset";
  /** 44px by default, 48px for big CTAs. */
  size?: "md" | "lg";
  /** Pure black primary (white in dark mode), used on the landing. */
  ink?: boolean;
};

// Shared with links that look like buttons.
export function buttonStyles({
  variant = "primary",
  on = "card",
  size = "md",
  ink = false,
}: ButtonStyle = {}) {
  return cx(
    "inline-flex shrink-0 cursor-pointer items-center justify-center gap-2 whitespace-nowrap rounded-full px-5 text-body-sm font-normal transition duration-120 ease-out active:scale-[.98] disabled:pointer-events-none disabled:opacity-40",
    size === "md" ? "h-11" : "h-12 px-6",
    variant === "primary" &&
      (ink
        ? "bg-ink text-on-inverse hover:bg-ink/85"
        : "bg-inverse text-on-inverse hover:bg-inverse/90"),
    variant === "secondary" &&
      (on === "card"
        ? "bg-control text-fg hover:bg-inset"
        : "bg-raised text-fg hover:bg-control"),
    variant === "outline" &&
      "border border-outline bg-transparent text-fg hover:bg-fg/5",
  );
}

type ButtonProps = ComponentProps<"button"> &
  ButtonStyle & {
    icon?: LucideIcon;
    iconPosition?: "start" | "end";
  };

export function Button({
  variant,
  on,
  size,
  ink,
  icon: Icon,
  iconPosition = "start",
  className,
  children,
  type = "button",
  ...props
}: ButtonProps) {
  const icon = Icon ? <Icon size={16} aria-hidden /> : null;

  return (
    <button
      type={type}
      className={cx(buttonStyles({ variant, on, size, ink }), className)}
      {...props}
    >
      {iconPosition === "start" && icon}
      {children}
      {iconPosition === "end" && icon}
    </button>
  );
}
