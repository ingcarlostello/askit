import { cx } from "@/lib/cx";

type SectionHeadingProps = {
  id: string;
  eyebrow: string;
  title: string;
  text?: string;
  /** Eyebrow pill in grey when the section sits on a white panel. */
  onWhite?: boolean;
  align?: "center" | "start";
};

export function Eyebrow({ children, onWhite = false }: { children: string; onWhite?: boolean }) {
  return (
    <span
      className={cx(
        "inline-flex h-8 items-center gap-2 self-center rounded-full px-3.5 text-label",
        onWhite ? "bg-control" : "bg-card",
      )}
    >
      <span aria-hidden className="size-2 rounded-full bg-lime" />
      {children}
    </span>
  );
}

export function SectionHeading({
  id,
  eyebrow,
  title,
  text,
  onWhite = false,
  align = "center",
}: SectionHeadingProps) {
  return (
    <div
      className={cx(
        "flex flex-col gap-4",
        align === "center" ? "items-center text-center" : "items-start text-left [&>span]:self-start",
      )}
    >
      <Eyebrow onWhite={onWhite}>{eyebrow}</Eyebrow>
      <h2 id={id} className="max-w-180 text-section font-normal text-balance">
        {title}
      </h2>
      {text && <p className="max-w-130 text-body text-fg-muted">{text}</p>}
    </div>
  );
}
