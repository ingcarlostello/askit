"use client";

import { useEffect, useRef, useState } from "react";
import { cx } from "@/lib/cx";

type Edges = { start: boolean; end: boolean };

// Questions a click asks (design 2b). In a row of 40px pills that scrolls
// sideways, faded at the end with more to see (plan, 7m); or, on a grey block
// (a chat's first use), wrapped and centered in white pills of at least 44px,
// where a long question takes two lines.
export function SuggestedQuestions({
  label,
  questions,
  layout = "row",
  align = "center",
  onCard = false,
  disabled = false,
  onAsk,
  className,
}: {
  label: string;
  questions: string[];
  layout?: "row" | "wrap";
  /** Where wrapped pills line up: centered on a chat's first use, at the start under a bubble. */
  align?: "center" | "start";
  /** Wrapped pills on a white card, not a grey block: outlined, their text at the start (design 2e). */
  onCard?: boolean;
  /** While an answer is on its way: one question at a time. */
  disabled?: boolean;
  onAsk?: (question: string) => void;
  className?: string;
}) {
  const isWrapped = layout === "wrap";
  const { rowRef, edges } = useScrollEdges(questions.join("\n"));

  return (
    <ul
      ref={rowRef}
      aria-label={label}
      className={cx(
        "flex gap-2",
        isWrapped
          ? cx("flex-wrap", align === "center" ? "justify-center" : "justify-start")
          : "-mx-1 overflow-x-auto px-1 pb-1 [scrollbar-width:none]",
        edges.start && edges.end ? "fade-x" : edges.end ? "fade-x-end" : edges.start && "fade-x-start",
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
                ? cx(
                    "min-h-11 bg-raised py-2.5 hover:bg-inset",
                    onCard ? "border border-separator px-4 text-left" : "px-4.5",
                  )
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

// Which ends of the row have more to see, measured again as it scrolls, as it
// resizes and when its questions change. An effect, since only the browser
// knows the row's width.
function useScrollEdges(content: string) {
  const rowRef = useRef<HTMLUListElement>(null);
  const [edges, setEdges] = useState<Edges>({ start: false, end: false });

  useEffect(() => {
    const row = rowRef.current;
    if (!row) return;
    const measure = () => {
      const start = row.scrollLeft > 1;
      const end = row.scrollLeft + row.clientWidth < row.scrollWidth - 1;
      setEdges((previous) =>
        previous.start === start && previous.end === end ? previous : { start, end },
      );
    };
    measure();
    row.addEventListener("scroll", measure, { passive: true });
    const observer = new ResizeObserver(measure);
    observer.observe(row);
    return () => {
      row.removeEventListener("scroll", measure);
      observer.disconnect();
    };
  }, [content]);

  return { rowRef, edges };
}
