import React, { useState } from "react";
import { Link, Navigate, useNavigate, useSearchParams } from "react-router-dom";
import { AlertCircle, ArrowLeft, BookOpen, Feather, Loader2 } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { ApiError } from "../services/apiClient";
import type { AccountPersona } from "../types/api";
import { BrandMark } from "../components/ui/BrandMark";

const GENRE_OPTIONS = [
  "Dark Fantasy",
  "Gothic Mystery",
  "Literary Fiction",
  "Sci-Fi",
  "Historical Romance",
  "Magical Realism",
];

export function AuthPage() {
  const { user, login, register } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();

  const initialMode = searchParams.get("mode") === "register" ? "register" : "login";
  const [mode, setMode] = useState<"login" | "register">(initialMode);

  // Shared & Login fields
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");

  // Registration fields
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [persona, setPersona] = useState<AccountPersona>("both");
  const [favoriteGenres, setFavoriteGenres] = useState<string[]>(["Dark Fantasy"]);

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (user) {
    return <Navigate to="/dashboard" replace />;
  }

  const switchMode = (nextMode: "login" | "register") => {
    setMode(nextMode);
    setError(null);
    setSearchParams({ mode: nextMode });
  };

  const toggleGenre = (genre: string) => {
    setFavoriteGenres((prev) =>
      prev.includes(genre) ? prev.filter((g) => g !== genre) : [...prev, genre].slice(0, 6)
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (mode === "login") {
        await login(identifier, password);
      } else {
        await register({
          email,
          username,
          password,
          display_name: displayName,
          persona,
          favorite_genres: favoriteGenres,
        });
      }
      navigate("/dashboard", { replace: true });
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError("Unable to reach NovelNest servers. Please verify the backend is running.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col bg-surface text-ink">
      <div className="mx-auto flex w-full max-w-5xl items-center justify-between px-4 py-6 sm:px-6">
        <Link to="/" className="inline-flex items-center gap-2 text-xs font-medium text-ink-muted hover:text-ink">
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to NovelNest
        </Link>
        <BrandMark compact />
      </div>

      <div className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center px-4 pb-12">
        <div className="folio-card rounded-2xl p-7 shadow-folio">
          <div className="mb-6 text-center">
            <h1 className="literary-heading text-3xl font-semibold text-ink">
              {mode === "login" ? "Return to Your Study" : "Claim Your Desk"}
            </h1>
            <p className="mt-1.5 text-xs text-ink-muted">
              {mode === "login"
                ? "Sign in to access your manuscripts, worlds, and reading shelves."
                : "One account unlocks both Writer’s Studio and Reader’s Corner."}
            </p>
          </div>

          <div className="mb-6 grid grid-cols-2 rounded-xl border border-border bg-surface p-1">
            <button
              type="button"
              onClick={() => switchMode("login")}
              className={`rounded-lg py-2 text-xs font-semibold transition ${
                mode === "login"
                  ? "bg-antique-gold text-charcoal-950"
                  : "text-ink-muted hover:text-ink"
              }`}
            >
              Sign in
            </button>
            <button
              type="button"
              onClick={() => switchMode("register")}
              className={`rounded-lg py-2 text-xs font-semibold transition ${
                mode === "register"
                  ? "bg-antique-gold text-charcoal-950"
                  : "text-ink-muted hover:text-ink"
              }`}
            >
              Create account
            </button>
          </div>

          {error && (
            <div
              role="alert"
              className="mb-4 flex items-start gap-2 rounded-xl border border-dusty-rose/45 bg-dusty-rose/10 px-3.5 py-2.5 text-xs text-dusty-rose"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === "login" ? (
              <div>
                <label className="mb-1.5 block text-xs font-medium text-ink-muted">
                  Email or Username
                </label>
                <input
                  type="text"
                  required
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="elena@novelnest.lit or elenavance"
                  className="w-full rounded-xl border border-border bg-surface px-3.5 py-2.5 text-sm text-ink outline-none transition focus:border-antique-gold"
                />
              </div>
            ) : (
              <>
                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <label className="mb-1.5 block text-xs font-medium text-ink-muted">
                      Display Name
                    </label>
                    <input
                      type="text"
                      required
                      minLength={2}
                      value={displayName}
                      onChange={(e) => setDisplayName(e.target.value)}
                      placeholder="Elena Vance"
                      className="w-full rounded-xl border border-border bg-surface px-3.5 py-2 text-sm text-ink outline-none focus:border-antique-gold"
                    />
                  </div>
                  <div>
                    <label className="mb-1.5 block text-xs font-medium text-ink-muted">
                      Username
                    </label>
                    <input
                      type="text"
                      required
                      minLength={3}
                      pattern="^[a-zA-Z0-9_]+$"
                      value={username}
                      onChange={(e) => setUsername(e.target.value)}
                      placeholder="elenavance"
                      className="w-full rounded-xl border border-border bg-surface px-3.5 py-2 text-sm text-ink outline-none focus:border-antique-gold"
                    />
                  </div>
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-ink-muted">
                    Email Address
                  </label>
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="elena@novelnest.lit"
                    className="w-full rounded-xl border border-border bg-surface px-3.5 py-2 text-sm text-ink outline-none focus:border-antique-gold"
                  />
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-ink-muted">
                    Primary Focus
                  </label>
                  <div className="grid grid-cols-3 gap-2">
                    {(
                      [
                        { id: "both", label: "Both", icon: Feather },
                        { id: "writer", label: "Writer", icon: Feather },
                        { id: "reader", label: "Reader", icon: BookOpen },
                      ] as const
                    ).map((opt) => (
                      <button
                        key={opt.id}
                        type="button"
                        onClick={() => setPersona(opt.id)}
                        className={`rounded-lg border px-2 py-2 text-xs font-medium transition ${
                          persona === opt.id
                            ? "border-antique-gold bg-antique-gold/15 text-antique-gold"
                            : "border-border bg-surface text-ink-muted hover:text-ink"
                        }`}
                      >
                        {opt.label}
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-ink-muted">
                    Favorite Genres
                  </label>
                  <div className="flex flex-wrap gap-1.5">
                    {GENRE_OPTIONS.map((genre) => {
                      const active = favoriteGenres.includes(genre);
                      return (
                        <button
                          key={genre}
                          type="button"
                          onClick={() => toggleGenre(genre)}
                          className={`rounded-full border px-2.5 py-1 text-[11px] font-medium transition ${
                            active
                              ? "border-muted-lavender bg-muted-lavender/20 text-muted-lavender"
                              : "border-border bg-surface text-ink-muted hover:text-ink"
                          }`}
                        >
                          {genre}
                        </button>
                      );
                    })}
                  </div>
                </div>
              </>
            )}

            <div>
              <label className="mb-1.5 block text-xs font-medium text-ink-muted">
                Password
              </label>
              <input
                type="password"
                required
                minLength={mode === "register" ? 8 : 1}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder={mode === "register" ? "At least 8 characters" : "Enter password"}
                className="w-full rounded-xl border border-border bg-surface px-3.5 py-2.5 text-sm text-ink outline-none focus:border-antique-gold"
              />
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-antique-gold py-2.5 text-sm font-semibold text-charcoal-950 transition hover:brightness-110 disabled:opacity-60"
            >
              {submitting && <Loader2 className="h-4 w-4 animate-spin" />}
              {mode === "login" ? "Sign in to NovelNest" : "Create NovelNest Account"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
