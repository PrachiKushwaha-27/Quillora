import { Feather } from "lucide-react";

interface BrandMarkProps {
  compact?: boolean;
}

export function BrandMark({ compact = false }: BrandMarkProps) {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-antique-gold/40 bg-antique-gold/10 text-antique-gold shadow-sm">
        <Feather className="h-4 w-4" />
      </div>
      {!compact && (
        <div className="leading-tight">
          <span className="literary-heading block text-xl font-bold tracking-wide text-ink">
            NovelNest
          </span>
          <span className="block text-[10px] tracking-[0.16em] uppercase text-ink-muted">
            Literary Universe
          </span>
        </div>
      )}
    </div>
  );
}
