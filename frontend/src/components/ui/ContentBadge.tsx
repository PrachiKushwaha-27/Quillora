import type { ContentCategory } from "../../types/api";

interface ContentBadgeProps {
  category: ContentCategory;
  className?: string;
}

const STYLES: Record<
  ContentCategory,
  { label: string; classes: string }
> = {
  canonical: {
    label: "Canonical Edition",
    classes:
      "border-antique-gold/40 bg-antique-gold/15 text-antique-gold",
  },
  draft: {
    label: "Private Draft",
    classes:
      "border-muted-lavender/40 bg-muted-lavender/15 text-muted-lavender",
  },
  non_canonical: {
    label: "Non-Canonical",
    classes:
      "border-dusty-rose/40 bg-dusty-rose/15 text-dusty-rose",
  },
};

export function ContentBadge({ category, className = "" }: ContentBadgeProps) {
  const style = STYLES[category];
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium tracking-wide uppercase ${style.classes} ${className}`}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {style.label}
    </span>
  );
}
