import { appIcons, type AppIconName } from "@/components/ui";

type ChatNoticeCardProps = {
  icon: AppIconName;
  title: string;
  detail: string;
};

// In place of the question box when a visitor can't ask now (design 2e): the
// spam guard's pause, or a link that stopped answering. The chat can still be
// read, sources included.
export function ChatNoticeCard({ icon, title, detail }: ChatNoticeCardProps) {
  const Icon = appIcons[icon];

  return (
    <div role="status" className="flex items-start gap-3 rounded-lg bg-control px-5 py-4">
      <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-card">
        <Icon size={18} aria-hidden />
      </span>
      <div className="flex min-w-0 flex-col gap-1">
        <p className="font-medium">{title}</p>
        <p className="text-body-sm text-fg-muted">{detail}</p>
      </div>
    </div>
  );
}
