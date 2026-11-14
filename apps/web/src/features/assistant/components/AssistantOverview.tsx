import { getTranslations } from "next-intl/server";
import { LoadError } from "@/components/LoadError";
import { getAssistant, getPreviewSamples, listGeneratedQuestions } from "../assistant.service";
import { AssistantTitle } from "./AssistantTitle";
import { AssistantWorkspace } from "./AssistantWorkspace";

// The page, read with the owner's session (design 2d): the form and its
// preview, or why they couldn't load.
export async function AssistantOverview() {
  // Not awaited: the model may write Askit's suggestions first, and the form
  // shows at once; only their list and pills wait for them.
  const generated = listGeneratedQuestions();
  const [result, samples, t] = await Promise.all([
    getAssistant(),
    getPreviewSamples(),
    getTranslations("assistant"),
  ]);

  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <AssistantTitle />
      {result.ok ? (
        <AssistantWorkspace saved={result.value} samples={samples} generated={generated} />
      ) : (
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      )}
    </div>
  );
}
