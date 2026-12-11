import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArcElement,
  Chart as ChartJS,
  Legend,
  Tooltip,
} from "chart.js";
import { Doughnut } from "react-chartjs-2";
import {
  AlertCircle,
  ArrowRight,
  BookOpen,
  Clock,
  Feather,
  Flame,
  Globe2,
  Loader2,
  Quote,
  Sparkles,
  Users2,
} from "lucide-react";
import { apiClient, ApiError } from "../services/apiClient";
import type { DashboardSummary } from "../types/api";
import { ContentBadge } from "../components/ui/ContentBadge";
import { EmptyState } from "../components/ui/EmptyState";

ChartJS.register(ArcElement, Tooltip, Legend);

export function DashboardPage() {
  const [data, setData] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const load = async () => {
      try {
        const res = await apiClient.getDashboard();
        if (active) setData(res);
      } catch (err) {
        if (active) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load your literary dashboard."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    };
    void load();
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="flex items-center gap-3 text-sm text-ink-muted">
          <Loader2 className="h-5 w-5 animate-spin text-antique-gold" />
          Opening your literary study...
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="folio-card flex items-center gap-3 rounded-2xl p-6 text-sm text-dusty-rose">
        <AlertCircle className="h-5 w-5 shrink-0" />
        <span>{error || "Dashboard unavailable."}</span>
      </div>
    );
  }

  const { stats } = data;
  const chartHasValues =
    stats.novels_written > 0 || stats.books_in_library > 0 || stats.saved_quotes_count > 0;

  const activityChartData = {
    labels: ["Manuscripts Written", "Books in Library", "Saved Quotes"],
    datasets: [
      {
        data: chartHasValues
          ? [stats.novels_written, stats.books_in_library, stats.saved_quotes_count]
          : [1, 1, 1],
        backgroundColor: chartHasValues
          ? ["#C8A45D", "#9E8FB2", "#C2858C"]
          : ["rgba(200,164,93,0.22)", "rgba(158,143,178,0.22)", "rgba(194,133,140,0.22)"],
        borderWidth: 0,
      },
    ],
  };

  return (
    <div className="space-y-8">
      {/* Welcome Banner & Daily Prompt */}
      <section className="grid gap-6 lg:grid-cols-12">
        <div className="folio-card flex flex-col justify-between rounded-2xl p-6 shadow-card lg:col-span-7">
          <div>
            <p className="text-[11px] font-semibold tracking-[0.18em] uppercase text-antique-gold">
              Personal Athenaeum
            </p>
            <h1 className="literary-heading mt-2 text-3xl font-semibold text-ink sm:text-4xl">
              {data.welcome_heading}
            </h1>
            <p className="prose-literary mt-2 text-base italic text-ink-muted">
              “{data.welcome_subtitle}”
            </p>
          </div>

          <div className="mt-6 flex flex-wrap gap-3">
            <Link
              to="/studio"
              className="inline-flex items-center gap-2 rounded-xl bg-antique-gold px-4 py-2 text-xs font-semibold text-charcoal-950 transition hover:brightness-110"
            >
              <Feather className="h-3.5 w-3.5" />
              Open Writer’s Studio
            </Link>
            <Link
              to="/discover"
              className="inline-flex items-center gap-2 rounded-xl border border-border bg-surface px-4 py-2 text-xs font-medium text-ink transition hover:border-muted-lavender/50"
            >
              <BookOpen className="h-3.5 w-3.5 text-muted-lavender" />
              Explore Published Canon
            </Link>
          </div>
        </div>

        {/* Daily Creative Prompt */}
        <div className="folio-card flex flex-col justify-between rounded-2xl p-6 shadow-card lg:col-span-5">
          <div>
            <div className="flex items-center justify-between gap-2">
              <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold tracking-[0.16em] uppercase text-muted-lavender">
                <Sparkles className="h-3.5 w-3.5" />
                Daily Creative Prompt
              </span>
              <span className="rounded-full border border-border bg-surface px-2.5 py-0.5 text-[10px] uppercase text-ink-muted">
                {data.daily_prompt.challenge_type.replace("_", " ")}
              </span>
            </div>
            <h2 className="literary-heading mt-3 text-xl font-semibold text-ink">
              {data.daily_prompt.title}
            </h2>
            <p className="prose-literary mt-2 text-sm leading-relaxed text-ink-muted">
              {data.daily_prompt.prompt_text}
            </p>
          </div>

          <Link
            to="/playground"
            className="mt-4 inline-flex items-center gap-1.5 text-xs font-semibold text-antique-gold hover:underline"
          >
            Respond in Story Playground
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </section>

      {/* Reading & Writing Statistics */}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="folio-card rounded-2xl p-5">
          <div className="flex items-center justify-between text-xs text-ink-muted">
            <span>Words Written</span>
            <Feather className="h-4 w-4 text-antique-gold" />
          </div>
          <p className="literary-heading mt-2 text-3xl font-semibold text-ink">
            {stats.total_words_written.toLocaleString()}
          </p>
          <p className="mt-1 text-[11px] text-ink-muted">
            Daily goal: {stats.daily_word_goal.toLocaleString()} words
          </p>
        </div>

        <div className="folio-card rounded-2xl p-5">
          <div className="flex items-center justify-between text-xs text-ink-muted">
            <span>Manuscripts</span>
            <BookOpen className="h-4 w-4 text-muted-lavender" />
          </div>
          <p className="literary-heading mt-2 text-3xl font-semibold text-ink">
            {stats.novels_written}
          </p>
          <p className="mt-1 text-[11px] text-ink-muted">
            {stats.published_novels} canonical edition{stats.published_novels === 1 ? "" : "s"}
          </p>
        </div>

        <div className="folio-card rounded-2xl p-5">
          <div className="flex items-center justify-between text-xs text-ink-muted">
            <span>Reading & Writing Streaks</span>
            <Flame className="h-4 w-4 text-dusty-rose" />
          </div>
          <p className="literary-heading mt-2 text-3xl font-semibold text-ink">
            {stats.reading_streak_days}d / {stats.writing_streak_days}d
          </p>
          <p className="mt-1 text-[11px] text-ink-muted">
            {stats.completed_books} completed · {stats.books_in_library} shelved
          </p>
        </div>

        <div className="folio-card flex items-center justify-between gap-4 rounded-2xl p-5">
          <div>
            <div className="flex items-center gap-1.5 text-xs text-ink-muted">
              <Quote className="h-3.5 w-3.5 text-antique-gold" />
              <span>Literary Footprint</span>
            </div>
            <p className="mt-2 text-xs text-ink-muted">
              {stats.saved_quotes_count} saved quotes
            </p>
            <p className="mt-0.5 text-[11px] text-ink-muted">
              {chartHasValues ? "Active balance" : "Starter overview"}
            </p>
          </div>
          <div className="h-16 w-16 shrink-0">
            <Doughnut
              data={activityChartData}
              options={{
                plugins: { legend: { display: false } },
                cutout: "66%",
                maintainAspectRatio: true,
              }}
            />
          </div>
        </div>
      </section>

      {/* Continue Writing & Continue Reading */}
      <section className="grid gap-6 lg:grid-cols-2">
        <div className="folio-card rounded-2xl p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="literary-heading text-2xl font-semibold text-ink">
              Continue Writing
            </h2>
            <Link to="/studio" className="text-xs font-medium text-antique-gold hover:underline">
              Writer’s Studio
            </Link>
          </div>
          {data.continue_writing.length === 0 ? (
            <EmptyState
              icon={<Feather className="h-5 w-5" />}
              title="No active drafts yet"
              description="Open Writer’s Studio to start a private draft with AI plot outlining and continuity tracking."
              actionLabel="Start a New Novel"
              actionTo="/studio"
            />
          ) : (
            <div className="space-y-3">
              {data.continue_writing.map((novel) => (
                <div
                  key={novel.id}
                  className="flex items-center justify-between rounded-xl border border-border bg-surface p-4"
                >
                  <div>
                    <p className="font-medium text-ink">{novel.title}</p>
                    <p className="mt-0.5 text-xs text-ink-muted">
                      {novel.genre} · {novel.word_count_total.toLocaleString()} words
                    </p>
                  </div>
                  <ContentBadge category={novel.content_category} />
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="folio-card rounded-2xl p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="literary-heading text-2xl font-semibold text-ink">
              Continue Reading
            </h2>
            <Link to="/readers-corner" className="text-xs font-medium text-muted-lavender hover:underline">
              Reader’s Corner
            </Link>
          </div>
          {data.continue_reading.length === 0 ? (
            <EmptyState
              icon={<BookOpen className="h-5 w-5" />}
              title="Your reading desk is clear"
              description="Discover canonical editions published by other authors and track chapters, bookmarks, and quotes."
              actionLabel="Browse Discover"
              actionTo="/discover"
            />
          ) : (
            <div className="space-y-3">
              {data.continue_reading.map((novel) => (
                <div
                  key={novel.id}
                  className="rounded-xl border border-border bg-surface p-4"
                >
                  <div className="flex items-center justify-between">
                    <p className="font-medium text-ink">{novel.title}</p>
                    <span className="text-xs text-antique-gold">
                      Ch. {novel.current_chapter_number ?? 1}
                    </span>
                  </div>
                  <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-surface-muted">
                    <div
                      className="h-full rounded-full bg-antique-gold"
                      style={{ width: `${Math.min(100, novel.progress_percent ?? 0)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Universes, Favourite Characters, Recent Novels & AI Suggestions */}
      <section className="grid gap-6 lg:grid-cols-3">
        {/* Fictional Universes */}
        <div className="folio-card rounded-2xl p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="literary-heading text-xl font-semibold text-ink">
              Your Fictional Universes
            </h2>
            <Globe2 className="h-4 w-4 text-muted-lavender" />
          </div>
          {data.universes.length === 0 ? (
            <EmptyState
              icon={<Globe2 className="h-5 w-5" />}
              title="No universes forged"
              description="Create interconnected kingdoms, rules, and timelines in World Builder."
              actionLabel="Open World Builder"
              actionTo="/world-builder"
            />
          ) : (
            <div className="space-y-3">
              {data.universes.map((uni) => (
                <div key={uni.id} className="rounded-xl border border-border bg-surface p-3.5">
                  <p className="font-medium text-ink">{uni.name}</p>
                  <p className="mt-0.5 text-xs text-ink-muted">
                    {uni.location_count} locations · {uni.rule_count} rules
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Favourite Characters */}
        <div className="folio-card rounded-2xl p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="literary-heading text-xl font-semibold text-ink">
              Favourite Characters
            </h2>
            <Users2 className="h-4 w-4 text-dusty-rose" />
          </div>
          {data.favourite_characters.length === 0 ? (
            <EmptyState
              icon={<Users2 className="h-5 w-5" />}
              title="No characters cast yet"
              description="Design richly motivated characters with secrets and arcs in Characterverse."
              actionLabel="Enter Characterverse"
              actionTo="/characterverse"
            />
          ) : (
            <div className="space-y-3">
              {data.favourite_characters.map((char) => (
                <div key={char.id} className="rounded-xl border border-border bg-surface p-3.5">
                  <p className="font-medium text-ink">{char.name}</p>
                  <p className="mt-0.5 text-xs text-ink-muted">
                    {char.role_in_story || "Character"}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* AI Writing Suggestions */}
        <div className="folio-card rounded-2xl p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="literary-heading text-xl font-semibold text-ink">
              AI Writing Suggestions
            </h2>
            <Sparkles className="h-4 w-4 text-antique-gold" />
          </div>
          <div className="space-y-3">
            {data.ai_suggestions.map((suggestion) => (
              <div
                key={suggestion.title}
                className="rounded-xl border border-border bg-surface p-4"
              >
                <span className="text-[10px] font-semibold tracking-wider uppercase text-muted-lavender">
                  {suggestion.category}
                </span>
                <h3 className="mt-1 text-sm font-semibold text-ink">
                  {suggestion.title}
                </h3>
                <p className="mt-1 text-xs leading-relaxed text-ink-muted">
                  {suggestion.description}
                </p>
                <Link
                  to={suggestion.target_route}
                  className="mt-3 inline-flex items-center gap-1 text-xs font-semibold text-antique-gold hover:underline"
                >
                  {suggestion.action_label}
                  <ArrowRight className="h-3 w-3" />
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Recently Opened Novels */}
      <section className="folio-card rounded-2xl p-6">
        <div className="mb-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Clock className="h-4 w-4 text-antique-gold" />
            <h2 className="literary-heading text-xl font-semibold text-ink">
              Recently Opened Novels
            </h2>
          </div>
          <Link to="/library" className="text-xs font-medium text-ink-muted hover:text-ink">
            View My Library
          </Link>
        </div>

        {data.recent_novels.length === 0 ? (
          <p className="text-xs text-ink-muted">
            Novels you draft or read will appear here automatically for quick resumption.
          </p>
        ) : (
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {data.recent_novels.map((novel) => (
              <div
                key={novel.id}
                className="rounded-xl border border-border bg-surface p-4"
              >
                <div className="flex items-start justify-between gap-2">
                  <p className="font-medium text-ink">{novel.title}</p>
                  <ContentBadge category={novel.content_category} />
                </div>
                <p className="mt-1 text-xs text-ink-muted">
                  {novel.genre} · {novel.word_count_total.toLocaleString()} words
                </p>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
