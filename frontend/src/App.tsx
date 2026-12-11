import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { ThemeProvider } from "./context/ThemeContext";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { AppShell } from "./components/layout/AppShell";
import { LandingPage } from "./pages/LandingPage";
import { AuthPage } from "./pages/AuthPage";
import { DashboardPage } from "./pages/DashboardPage";
import { SettingsPage } from "./pages/SettingsPage";
import { ModuleBlueprintPage } from "./pages/ModuleBlueprintPage";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-surface text-ink-muted">
        <Loader2 className="h-6 w-6 animate-spin text-antique-gold" />
      </div>
    );
  }
  if (!user) {
    return <Navigate to="/auth?mode=login" replace />;
  }
  return <>{children}</>;
}

export function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/auth" element={<AuthPage />} />

            <Route
              element={
                <ProtectedRoute>
                  <AppShell />
                </ProtectedRoute>
              }
            >
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/settings" element={<SettingsPage />} />

              <Route
                path="/studio"
                element={
                  <ModuleBlueprintPage
                    title="Writer’s Studio"
                    phase="Phase 2"
                    contentCategory="draft"
                    summary="Distraction-free TipTap novel workspace with chapter navigation, version history, autosave, and non-destructive Gemini writing assistance."
                    capabilities={[
                      "Plot & outline generation",
                      "Chapter-by-chapter drafting",
                      "Accept / reject AI suggestion diff",
                      "Dialogue & description polish",
                      "Automatic version snapshots",
                      "Immutable canonical publishing",
                    ]}
                  />
                }
              />
              <Route
                path="/characterverse"
                element={
                  <ModuleBlueprintPage
                    title="Characterverse"
                    phase="Phase 3"
                    contentCategory="draft"
                    summary="Dedicated character development studio with rich psychological profiles, visual relationship graphs, and portrait generation."
                    capabilities={[
                      "Detailed personality & secret arcs",
                      "Visual relationship graph",
                      "AI character profile generator",
                      "Character portrait generation",
                    ]}
                  />
                }
              />
              <Route
                path="/world-builder"
                element={
                  <ModuleBlueprintPage
                    title="World Builder"
                    phase="Phase 4"
                    contentCategory="draft"
                    summary="Build interconnected fictional universes, kingdoms, magic/science rules, timelines, and pgvector-backed Story Memory RAG."
                    capabilities={[
                      "Locations & interactive world map",
                      "Magic & scientific rulebooks",
                      "Chronological story timelines",
                      "pgvector Story Memory retrieval",
                    ]}
                  />
                }
              />
              <Route
                path="/readers-corner"
                element={
                  <ModuleBlueprintPage
                    title="Reader’s Corner"
                    phase="Phase 5"
                    contentCategory="canonical"
                    summary="Customizable digital reading experience with adjustable typography, bookmarks, passage highlights, favourite quotes, and reading streaks."
                    capabilities={[
                      "Distraction-free chapter reader",
                      "Adjustable font, spacing & themes",
                      "Highlights & margin notes",
                      "Favourite quote vault",
                    ]}
                  />
                }
              />
              <Route
                path="/character-chat"
                element={
                  <ModuleBlueprintPage
                    title="AI Character Chat"
                    phase="Phase 3"
                    contentCategory="non_canonical"
                    summary="Spoiler-aware conversations with fictional characters grounded in their canonical memories, speaking style, and reader chapter progress."
                    capabilities={[
                      "Spoiler cutoff by chapter progress",
                      "Consistent character voice & lore",
                      "Strict non-canonical isolation",
                      "Conversation history",
                    ]}
                  />
                }
              />
              <Route
                path="/playground"
                element={
                  <ModuleBlueprintPage
                    title="Story Playground"
                    phase="Phase 7"
                    contentCategory="non_canonical"
                    summary="Explore Random Story Prompts, Mystery Mode investigations, Writing Challenges, and explicitly labeled Non-Canonical What-If Scenarios."
                    capabilities={[
                      "Random story & twist generator",
                      "Labeled Non-Canonical What-Ifs",
                      "Interactive Mystery Mode",
                      "Daily writing challenges",
                    ]}
                  />
                }
              />
              <Route
                path="/discover"
                element={
                  <ModuleBlueprintPage
                    title="Discover"
                    phase="Phase 6"
                    contentCategory="canonical"
                    summary="Browse trending and recently published canonical editions across genres, curate reading lists, and follow favourite authors."
                    capabilities={[
                      "Trending & new canonical editions",
                      "Genre & category filtering",
                      "Author spotlights",
                      "Curated reading lists",
                    ]}
                  />
                }
              />
              <Route
                path="/library"
                element={
                  <ModuleBlueprintPage
                    title="My Library"
                    phase="Phase 5"
                    contentCategory="canonical"
                    summary="Your personal digital bookshelf organizing Currently Reading, Want to Read, Completed Books, Favourites, and reading history."
                    capabilities={[
                      "Four-shelf bookshelf organization",
                      "Reading progress tracking",
                      "Saved bookmarks & highlights",
                      "Personal reading statistics",
                    ]}
                  />
                }
              />
              <Route
                path="/community"
                element={
                  <ModuleBlueprintPage
                    title="Community"
                    phase="Phase 6"
                    contentCategory="canonical"
                    summary="Discuss reader theories, post reviews and chapter comments, and connect with authors—stored separately from canonical manuscripts."
                    capabilities={[
                      "Ratings & literary reviews",
                      "Chapter theory discussions",
                      "Author following & notifications",
                      "Content moderation & reporting",
                    ]}
                  />
                }
              />
            </Route>

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
