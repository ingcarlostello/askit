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
          onGray ? "bg-white" : "bg-control",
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
  /** Page, row or slide, already translated: "p. 3", "fila 12"… */
  location: string;
};

export function SourceChip({
  file,
  location,
  className,
  type = "button",
  ...props
}: SourceChipProps) {
  return (
    <button
      type={type}
      className={cx(
        "inline-flex h-7 max-w-full cursor-pointer items-center gap-1.5 rounded-md bg-inset px-2.5 text-caption text-fg transition-colors duration-120 hover:bg-control",
        className,
      )}
      {...props}
    >
      <File size={13} aria-hidden className="shrink-0" />
      <span className="truncate">
        {file} · {location}
      </span>
    </button>
  );
}

// Quoted fragment of a source document. Wrap the matching words in <mark>.
export function CitedPassage({
  children,
  className,
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <blockquote
      className={cx(
        "rounded-lg bg-inset p-4 text-body-sm text-fg [&_mark]:rounded-sm [&_mark]:bg-lime-pale [&_mark]:px-0.5 [&_mark]:text-fg",
        className,
      )}
    >
      {children}
    </blockquote>
  );
}

// 40px pills in one row that scrolls sideways.
export function SuggestedQuestions({
  label,
  questions,
  className,
}: {
  label: string;
  questions: string[];
  className?: string;
}) {
  return (
    <ul
      aria-label={label}
      className={cx(
        "-mx-1 flex gap-2 overflow-x-auto px-1 pb-1 [scrollbar-width:none]",
        className,
      )}
    >
      {questions.map((q) => (
        <li key={q} className="shrink-0">
          <button
            type="button"
            className="h-10 cursor-pointer whitespace-nowrap rounded-full bg-inset px-4 text-body-sm text-fg transition-colors duration-120 hover:bg-control"
          >
            {q}
          </button>
        </li>
      ))}
    </ul>
  );
}
