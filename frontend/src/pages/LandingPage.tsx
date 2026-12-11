import { Link, Navigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight,
  BookOpen,
  Feather,
  Globe2,
  Lock,
  Moon,
  ShieldCheck,
  Sparkles,
  Sun,
  Users2,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import { BrandMark } from "../components/ui/BrandMark";
import { ContentBadge } from "../components/ui/ContentBadge";

const PILLARS = [
  {
    icon: Sparkles,
    title: "AI as a Creative Partner",
    accent: "text-muted-lavender",
    description:
      "Context-aware assistance grounded in your outline, character arcs, world rules, and Story Memory—never overwriting your prose.",
  },
  {
    icon: Lock,
    title: "Author Ownership & Story Integrity",
    accent: "text-antique-gold",
    description:
      "Once published, canonical editions and endings remain permanently immutable. Reader what-ifs stay clearly labeled as non-canonical.",
  },
  {
    icon: Globe2,
    title: "Immersive Fictional Universes",
    accent: "text-dusty-rose",
    description:
      "Build kingdoms, timelines, and spoiler-aware AI characters readers can converse with without altering your story.",
  },
];

export function LandingPage() {
  const { user } = useAuth();
  const { theme, toggleTheme } = useTheme();

  if (user) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <div className="min-h-screen bg-surface text-ink">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-border/80 bg-surface/85 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <BrandMark />
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={toggleTheme}
              className="rounded-lg border border-border bg-surface-elevated p-2 text-ink-muted transition hover:text-ink"
              aria-label="Toggle color theme"
            >
              {theme === "dark" ? (
                <Sun className="h-4 w-4 text-antique-gold" />
              ) : (
                <Moon className="h-4 w-4 text-muted-lavender" />
              )}
            </button>
            <Link
              to="/auth?mode=login"
              className="rounded-lg border border-border px-3.5 py-2 text-xs font-medium text-ink transition hover:bg-surface-elevated"
            >
              Sign in
            </Link>
            <Link
              to="/auth?mode=register"
              className="inline-flex items-center gap-1.5 rounded-lg bg-antique-gold px-4 py-2 text-xs font-semibold text-charcoal-950 transition hover:brightness-110"
            >
              Enter the Athenaeum
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-border/70">
        <div className="mx-auto grid max-w-6xl gap-12 px-4 py-16 sm:px-6 lg:grid-cols-12 lg:py-24">
          <motion.div
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45 }}
            className="lg:col-span-7"
          >
            <p className="inline-flex items-center gap-2 rounded-full border border-antique-gold/35 bg-antique-gold/10 px-3 py-1 text-[11px] font-medium tracking-[0.14em] uppercase text-antique-gold">
              <Feather className="h-3.5 w-3.5" />
              AI-Powered Literary Universe
            </p>
            <h1 className="literary-heading mt-5 text-4xl font-semibold leading-[1.08] text-ink sm:text-6xl">
              Where imagination becomes a universe.
            </h1>
            <p className="prose-literary mt-5 max-w-2xl text-lg leading-relaxed text-ink-muted">
              NovelNest unites a distraction-free AI novel-writing studio,
              canonical digital library, world-building atlas, and spoiler-aware
              character conversations—all governed by strict author ownership.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-4">
              <Link
                to="/auth?mode=register"
                className="inline-flex items-center gap-2 rounded-xl bg-antique-gold px-6 py-3 text-sm font-semibold text-charcoal-950 shadow-card transition hover:brightness-110"
              >
                Begin Your First Manuscript
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/auth?mode=login"
                className="inline-flex items-center gap-2 rounded-xl border border-border bg-surface-elevated px-6 py-3 text-sm font-medium text-ink transition hover:border-antique-gold/40"
              >
                <BookOpen className="h-4 w-4 text-muted-lavender" />
                Resume Reading & Writing
              </Link>
            </div>
          </motion.div>

          {/* Story Integrity Showcase Card */}
          <motion.div
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="lg:col-span-5"
          >
            <div className="folio-card rounded-2xl p-6 shadow-folio">
              <div className="flex items-center justify-between border-b border-border pb-4">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="h-4 w-4 text-antique-gold" />
                  <span className="text-xs font-semibold tracking-wider uppercase text-ink-muted">
                    Story Integrity Guarantee
                  </span>
                </div>
                <ContentBadge category="canonical" />
              </div>

              <div className="mt-4 space-y-4">
                <div className="rounded-xl border border-border bg-surface p-4">
                  <p className="text-[11px] font-semibold tracking-wider uppercase text-antique-gold">
                    Published Canonical Edition · Locked
                  </p>
                  <p className="prose-literary mt-1.5 text-sm italic text-ink">
                    “Every reader experiences the exact tragic ending the author
                    sealed upon publication. No algorithm or reader prompt can
                    rewrite a published chapter.”
                  </p>
                </div>

                <div className="rounded-xl border border-dusty-rose/35 bg-dusty-rose/8 p-4">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[11px] font-semibold tracking-wider uppercase text-dusty-rose">
                      Reader Question: “What if she survived?”
                    </span>
                    <ContentBadge category="non_canonical" />
                  </div>
                  <p className="mt-2 text-xs leading-relaxed text-ink-muted">
                    <strong className="text-dusty-rose">
                      NON-CANONICAL WHAT-IF SCENARIO —
                    </strong>{" "}
                    This is an AI-generated hypothetical and is not part of the
                    original novel.
                  </p>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Core Philosophy Pillars */}
      <section className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
        <div className="mb-10 max-w-2xl">
          <p className="text-xs font-semibold tracking-[0.18em] uppercase text-muted-lavender">
            Core Product Philosophy
          </p>
          <h2 className="literary-heading mt-2 text-3xl font-semibold text-ink sm:text-4xl">
            Crafted for authors who protect their canon and readers who live inside worlds.
          </h2>
        </div>

        <div className="grid gap-6 md:grid-cols-3">
          {PILLARS.map((pillar) => {
            const Icon = pillar.icon;
            return (
              <div
                key={pillar.title}
                className="folio-card rounded-2xl p-6 transition hover:border-antique-gold/40"
              >
                <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-xl border border-border bg-surface">
                  <Icon className={`h-5 w-5 ${pillar.accent}`} />
                </div>
                <h3 className="literary-heading text-xl font-semibold text-ink">
                  {pillar.title}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-ink-muted">
                  {pillar.description}
                </p>
              </div>
            );
          })}
        </div>

        {/* Unified Account Callout */}
        <div className="mt-12 flex flex-col items-start justify-between gap-6 rounded-2xl border border-border bg-surface-elevated p-7 sm:flex-row sm:items-center">
          <div className="flex items-start gap-4">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-muted-lavender/40 bg-muted-lavender/15 text-muted-lavender">
              <Users2 className="h-5 w-5" />
            </div>
            <div>
              <h3 className="literary-heading text-2xl font-semibold text-ink">
                One account for reading, writing, and world-building
              </h3>
              <p className="mt-1 text-sm text-ink-muted">
                Switch seamlessly between drafting chapters in Writer’s Studio
                and curating shelves in Reader’s Corner.
              </p>
            </div>
          </div>
          <Link
            to="/auth?mode=register"
            className="shrink-0 rounded-xl border border-antique-gold/50 bg-antique-gold/15 px-5 py-2.5 text-xs font-semibold tracking-wide uppercase text-antique-gold transition hover:bg-antique-gold/25"
          >
            Create Free Account
          </Link>
        </div>
      </section>

      <footer className="border-t border-border py-8 text-center text-xs text-ink-muted">
        <p>NOVELNEST — Every story has a world. Every world has a story.</p>
      </footer>
    </div>
  );
}
