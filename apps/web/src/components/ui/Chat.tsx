import { File } from "lucide-react";
import type { ComponentProps, ReactNode } from "react";
import { cx } from "@/lib/cx";

type BubbleProps = {
  children: ReactNode;
  className?: string;
};

// Customer message: right-aligned, at most 80% wide.
export function CustomerBubble({ children, className }: BubbleProps) {
  return (
    <div className="flex justify-end">
      <div
        className={cx(
          "max-w-[80%] rounded-[16px_16px_4px_16px] bg-inset px-4 py-3 text-body-sm text-fg",
          className,
        )}
      >
        {children}
      </div>
    </div>
  );
}

type BotBubbleProps = BubbleProps & {
  /**
   * refusal: "That's not in my database" (amber left border).
   * invented: answer made up in no-documents mode (red left border).
   */
  tone?: "answer" | "refusal" | "invented";
  /** White bubble when the chat sits on a grey background. */
  onGray?: boolean;
};

export function BotBubble({
  tone = "answer",
  onGray = false,
  children,
  className,
}: BotBubbleProps) {
  return (
    <div className="flex justify-start">
      <div
        className={cx(
          "flex max-w-[90%] flex-col gap-3 rounded-[4px_16px_16px_16px] px-4 py-3 text-body-sm text-fg",
          onGray ? "bg-card" : "bg-control",
          tone === "refusal" && "border-l-3 border-warning",
          tone === "invented" && "border-l-3 border-danger",
          className,
        )}
      >
        {children}
      </div>
    </div>
  );
}

type SourceChipProps = Omit<ComponentProps<"button">, "children"> & {
  file: string;
  /** Page, row or slide, already translated: "p. 3", "fila 12"… None for a whole document. */
  location?: string;
  /** Its passage is the one open in the sources panel. */
  active?: boolean;
};

// A source inside a bot bubble (design 2b): 40px, the touch minimum, white on
// the bubble and dark while its passage is open. A button when it opens the
// passage (onClick); a plain label otherwise. When the chip doesn't fit, the
// file name is cut first: the location is what tells two chips of the same
// document apart.
export function SourceChip({
  file,
  location,
  active = false,
  className,
  type = "button",
  onClick,
  ...props
}: SourceChipProps) {
  const style = cx(
    "inline-flex h-10 max-w-full items-center gap-1.5 rounded-md px-3.5 text-label",
    active ? "bg-inverse text-on-inverse" : "bg-raised text-fg",
    className,
  );
  const content = (
    <>
      <File size={14} aria-hidden className="shrink-0" />
      {/* Short of room, the file name goes first: the location is what tells
          two chips of the same document apart. The factor is that large so the
          location's share of the shrinking stays under a pixel, or it would get
          its "…" while the file name still has room to give. */}
      <span className="min-w-12 shrink-99999 truncate">{file}</span>
      {location && (
        <>
          <span aria-hidden>·</span>
          <span className="truncate">{location}</span>
        </>
      )}
    </>
  );

  if (!onClick) return <span className={style}>{content}</span>;
  return (
    <button
      type={type}
      aria-pressed={active}
      onClick={onClick}
      className={cx(style, "cursor-pointer transition-colors duration-120", !active && "hover:bg-inset")}
      {...props}
    >
      {content}
    </button>
  );
}

// Quoted fragment of a source document, with its line breaks. Wrap the
// matching words in <mark>.
export function CitedPassage({
  children,
  on = "card",
  className,
}: {
  children: ReactNode;
  /** Inset on a card; raised (white), with a smaller radius, inside a control-colored row. */
  on?: "card" | "control";
  className?: string;
}) {
  return (
    <blockquote
      className={cx(
        "whitespace-pre-line p-4 text-body-sm text-fg [&_mark]:rounded-sm [&_mark]:bg-lime-pale [&_mark]:px-0.5 [&_mark]:text-fg",
        on === "card" ? "rounded-lg bg-inset" : "rounded-md bg-raised",
        className,
      )}
    >
      {children}
    </blockquote>
  );
}

// Questions a click asks (design 2b). In a row of 40px pills that scrolls
// sideways; or, on a grey block (a chat's first use), wrapped and centered in
// white pills of at least 44px, where a long question takes two lines.
export function SuggestedQuestions({
  label,
  questions,
  layout = "row",
  disabled = false,
  onAsk,
  className,
}: {
  label: string;
  questions: string[];
  layout?: "row" | "wrap";
  /** While an answer is on its way: one question at a time. */
  disabled?: boolean;
  onAsk?: (question: string) => void;
  className?: string;
}) {
  const isWrapped = layout === "wrap";
  return (
    <ul
      aria-label={label}
      className={cx(
        "flex gap-2",
        isWrapped
          ? "flex-wrap justify-center"
          : "-mx-1 overflow-x-auto px-1 pb-1 [scrollbar-width:none]",
        className,
      )}
    >
      {questions.map((question) => (
        <li key={question} className={cx(!isWrapped && "shrink-0")}>
          <button
            type="button"
            disabled={disabled}
            // Only with onAsk: a server page can show them, without a handler.
            onClick={onAsk && (() => onAsk(question))}
            className={cx(
              "cursor-pointer rounded-full text-body-sm text-fg transition-[background-color,opacity] duration-120 disabled:pointer-events-none disabled:opacity-40",
              isWrapped
                ? "min-h-11 bg-raised px-4.5 py-2.5 hover:bg-inset"
                : "h-10 whitespace-nowrap bg-inset px-4 hover:bg-control",
            )}
          >
            {question}
          </button>
        </li>
      ))}
    </ul>
  );
}
