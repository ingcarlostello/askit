import type { Ref } from "react";
import { Card } from "@/components/ui";
import type { ChatNamespace, ChatTextValues, SourcesView } from "./chat.types";
import { SourcesPanel } from "./SourcesPanel";

const TITLE_ID = "sources-title";

type SourcesAsideProps = {
  namespace: ChatNamespace;
  values?: ChatTextValues;
  view: SourcesView | null;
  onToggle?: (index: number) => void;
  panelRef?: Ref<HTMLElement>;
};

// Desktop: the sources in a card beside the chat. Taller than the screen, the
// card scrolls on its own.
export function SourcesAside({ namespace, values, view, onToggle, panelRef }: SourcesAsideProps) {
  return (
    // Focusable only from code: a source clicked with nothing open moves the focus here.
    <aside ref={panelRef} tabIndex={-1} aria-labelledby={TITLE_ID} className="outline-none">
      <Card className="lg:max-h-[calc(100dvh-(--spacing(8)))] lg:overflow-y-auto">
        <SourcesPanel
          namespace={namespace}
          values={values}
          titleId={TITLE_ID}
          view={view}
          onToggle={onToggle}
        />
      </Card>
    </aside>
  );
}
