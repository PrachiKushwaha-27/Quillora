import React, { useState } from "react";
import { CheckCircle2, Loader2, Save } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import { apiClient, ApiError } from "../services/apiClient";
import type { AccountPersona } from "../types/api";

export function SettingsPage() {
  const { user, setUserDirect } = useAuth();
  const { setTheme } = useTheme();

  const [displayName, setDisplayName] = useState(user?.profile.display_name ?? "");
  const [penName, setPenName] = useState(user?.profile.pen_name ?? "");
  const [bio, setBio] = useState(user?.profile.bio ?? "");
  const [persona, setPersona] = useState<AccountPersona>(
    user?.profile.persona ?? "both"
  );
  const [preferredTheme, setPreferredTheme] = useState<"dark" | "light">(
    user?.profile.preferred_theme ?? "dark"
  );
  const [dailyWordGoal, setDailyWordGoal] = useState(
    user?.profile.daily_word_goal ?? 1000
  );

  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSavedMsg(null);
    setErrorMsg(null);
    try {
      const updated = await apiClient.updateProfile({
        display_name: displayName,
        pen_name: penName || null,
        bio: bio || null,
        persona,
        preferred_theme: preferredTheme,
        daily_word_goal: dailyWordGoal,
      });
      setUserDirect(updated);
      setTheme(preferredTheme);
      setSavedMsg("Profile preferences saved to your NovelNest account.");
    } catch (err) {
      setErrorMsg(err instanceof ApiError ? err.message : "Failed to save settings.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <p className="text-[11px] font-semibold tracking-[0.18em] uppercase text-antique-gold">
          Account & Literary Identity
        </p>
        <h1 className="literary-heading mt-1 text-3xl font-semibold text-ink">
          Settings
        </h1>
        <p className="mt-1 text-sm text-ink-muted">
          Manage your public pen name, creative persona, daily writing target, and reading atmosphere.
        </p>
      </div>

      <form onSubmit={handleSave} className="folio-card space-y-5 rounded-2xl p-6 shadow-card">
        {savedMsg && (
          <div className="flex items-center gap-2 rounded-xl border border-antique-gold/40 bg-antique-gold/10 px-4 py-2.5 text-xs text-antique-gold">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>{savedMsg}</span>
          </div>
        )}
        {errorMsg && (
          <div className="rounded-xl border border-dusty-rose/40 bg-dusty-rose/10 px-4 py-2.5 text-xs text-dusty-rose">
            {errorMsg}
          </div>
        )}

        <div className="grid gap-4 sm:grid-cols-2">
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
              className="w-full rounded-xl border border-border bg-surface px-3.5 py-2 text-sm text-ink outline-none focus:border-antique-gold"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-ink-muted">
              Pen Name (Optional)
            </label>
            <input
              type="text"
              value={penName}
              onChange={(e) => setPenName(e.target.value)}
              placeholder="e.g., E. V. Thorne"
              className="w-full rounded-xl border border-border bg-surface px-3.5 py-2 text-sm text-ink outline-none focus:border-antique-gold"
            />
          </div>
        </div>

        <div>
          <label className="mb-1.5 block text-xs font-medium text-ink-muted">
            Author & Reader Bio
          </label>
          <textarea
            rows={3}
            value={bio}
            onChange={(e) => setBio(e.target.value)}
            placeholder="Describe the worlds you build or the genres you adore..."
            className="w-full rounded-xl border border-border bg-surface px-3.5 py-2 text-sm text-ink outline-none focus:border-antique-gold"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <div>
            <label className="mb-1.5 block text-xs font-medium text-ink-muted">
              Primary Persona
            </label>
            <select
              value={persona}
              onChange={(e) => setPersona(e.target.value as AccountPersona)}
              className="w-full rounded-xl border border-border bg-surface px-3 py-2 text-sm text-ink outline-none focus:border-antique-gold"
            >
              <option value="both">Reader & Writer</option>
              <option value="writer">Writer</option>
              <option value="reader">Reader</option>
            </select>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-medium text-ink-muted">
              Theme Atmosphere
            </label>
            <select
              value={preferredTheme}
              onChange={(e) => setPreferredTheme(e.target.value as "dark" | "light")}
              className="w-full rounded-xl border border-border bg-surface px-3 py-2 text-sm text-ink outline-none focus:border-antique-gold"
            >
              <option value="dark">Dark Academia</option>
              <option value="light">Sunlit Parchment</option>
            </select>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-medium text-ink-muted">
              Daily Word Goal
            </label>
            <input
              type="number"
              min={100}
              max={20000}
              step={100}
              value={dailyWordGoal}
              onChange={(e) => setDailyWordGoal(Number(e.target.value))}
              className="w-full rounded-xl border border-border bg-surface px-3.5 py-2 text-sm text-ink outline-none focus:border-antique-gold"
            />
          </div>
        </div>

        <div className="flex justify-end pt-2">
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 rounded-xl bg-antique-gold px-5 py-2.5 text-xs font-semibold text-charcoal-950 transition hover:brightness-110 disabled:opacity-60"
          >
            {saving ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Save className="h-4 w-4" />
            )}
            Save Preferences
          </button>
        </div>
      </form>
    </div>
  );
}
