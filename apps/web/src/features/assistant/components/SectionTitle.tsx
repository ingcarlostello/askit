// A card's title and the line under it (design 2d).
export function SectionTitle({ id, title, subtitle }: { id: string; title: string; subtitle: string }) {
  return (
    <div className="flex min-w-0 flex-col gap-1">
      <h2 id={id} className="text-card-title">
        {title}
      </h2>
      <p className="text-caption text-fg-muted">{subtitle}</p>
    </div>
  );
}
