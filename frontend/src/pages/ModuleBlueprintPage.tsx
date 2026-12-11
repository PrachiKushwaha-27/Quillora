import { Link } from "react-router-dom";
import { ArrowLeft, Layers } from "lucide-react";
import { ContentBadge } from "../components/ui/ContentBadge";
import type { ContentCategory } from "../types/api";

interface ModuleBlueprintPageProps {
  title: string;
  phase: string;
  contentCategory: ContentCategory;
  summary: string;
  capabilities: string[];
}

export function ModuleBlueprintPage({
  title,
  phase,
  contentCategory,
  summary,
  capabilities,
}: ModuleBlueprintPageProps) {
  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <Link
        to="/dashboard"
        className="inline-flex items-center gap-1.5 text-xs font-medium text-ink-muted hover:text-ink"
      >
        <ArrowLeft className="h-3.5 w-3.5" />
        Back to Dashboard
      </Link>

      <div className="folio-card rounded-2xl p-7 shadow-card">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold tracking-[0.16em] uppercase text-muted-lavender">
            <Layers className="h-3.5 w-3.5" />
            Scheduled for {phase}
          </span>
          <ContentBadge category={contentCategory} />
        </div>

        <h1 className="literary-heading mt-3 text-3xl font-semibold text-ink sm:text-4xl">
          {title}
        </h1>
        <p className="prose-literary mt-3 text-base leading-relaxed text-ink-muted">
          {summary}
        </p>

        <div className="mt-6 rounded-xl border border-border bg-surface p-5">
          <p className="text-xs font-semibold tracking-wider uppercase text-antique-gold">
            Database & Security Foundation Ready
          </p>
          <p className="mt-1 text-xs text-ink-muted">
            The normalized database schema and strict ownership/immutability guards for this module are already provisioned in Phase 1. Planned module capabilities:
          </p>
          <ul className="mt-3 grid gap-2 sm:grid-cols-2">
            {capabilities.map((cap) => (
              <li
                key={cap}
                className="flex items-center gap-2 text-xs text-ink"
              >
                <span className="h-1.5 w-1.5 rounded-full bg-antique-gold" />
                {cap}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
