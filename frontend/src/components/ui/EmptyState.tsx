import React from "react";
import { Link } from "react-router-dom";

interface EmptyStateProps {
  icon: React.ReactNode;
  title: string;
  description: string;
  actionLabel?: string;
  actionTo?: string;
}

export function EmptyState({
  icon,
  title,
  description,
  actionLabel,
  actionTo,
}: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-border bg-surface/50 px-6 py-8 text-center">
      <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-full border border-border bg-surface-elevated text-antique-gold">
        {icon}
      </div>
      <h4 className="literary-heading text-lg font-semibold text-ink">
        {title}
      </h4>
      <p className="mt-1 max-w-sm text-xs leading-relaxed text-ink-muted">
        {description}
      </p>
      {actionLabel && actionTo ? (
        <Link
          to={actionTo}
          className="mt-4 inline-flex items-center rounded-lg border border-antique-gold/40 bg-antique-gold/10 px-3.5 py-1.5 text-xs font-medium text-antique-gold transition hover:bg-antique-gold/20"
        >
          {actionLabel}
        </Link>
      ) : null}
    </div>
  );
}
