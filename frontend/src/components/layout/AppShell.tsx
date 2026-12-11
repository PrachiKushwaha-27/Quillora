import React, { useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import {
  BookMarked,
  BookOpen,
  Compass,
  Feather,
  Globe2,
  Home,
  Library,
  LogOut,
  Menu,
  MessageSquareHeart,
  Moon,
  Settings,
  Sparkles,
  Sun,
  Users,
  Users2,
  X,
} from "lucide-react";
import { AnimatePresence, motion } from "framer-motion";
import { useAuth } from "../../context/AuthContext";
import { useTheme } from "../../context/ThemeContext";
import { BrandMark } from "../ui/BrandMark";

interface NavItem {
  label: string;
  to: string;
  icon: React.ComponentType<{ className?: string }>;
  section: "Create" | "Explore" | "Account";
}

const NAV_ITEMS: NavItem[] = [
  { label: "Home", to: "/dashboard", icon: Home, section: "Create" },
  { label: "Writer’s Studio", to: "/studio", icon: Feather, section: "Create" },
  { label: "Characterverse", to: "/characterverse", icon: Users2, section: "Create" },
  { label: "World Builder", to: "/world-builder", icon: Globe2, section: "Create" },
  { label: "Reader’s Corner", to: "/readers-corner", icon: BookOpen, section: "Explore" },
  { label: "Character Chat", to: "/character-chat", icon: MessageSquareHeart, section: "Explore" },
  { label: "Story Playground", to: "/playground", icon: Sparkles, section: "Explore" },
  { label: "Discover", to: "/discover", icon: Compass, section: "Explore" },
  { label: "My Library", to: "/library", icon: Library, section: "Explore" },
  { label: "Community", to: "/community", icon: Users, section: "Explore" },
  { label: "Settings", to: "/settings", icon: Settings, section: "Account" },
];

export function AppShell() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();

  const sections: Array<NavItem["section"]> = ["Create", "Explore", "Account"];

  const renderNavLinks = (onNavigate?: () => void) => (
    <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-4" aria-label="Primary Navigation">
      {sections.map((section) => (
        <div key={section}>
          <p className="mb-1.5 px-3 text-[10px] font-semibold tracking-[0.18em] uppercase text-ink-muted/80">
            {section}
          </p>
          <div className="space-y-0.5">
            {NAV_ITEMS.filter((item) => item.section === section).map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={onNavigate}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
                      isActive
                        ? "border border-antique-gold/30 bg-antique-gold/12 text-antique-gold"
                        : "border border-transparent text-ink-muted hover:bg-surface-muted/60 hover:text-ink"
                    }`
                  }
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </div>
        </div>
      ))}
    </nav>
  );

  return (
    <div className="flex min-h-screen bg-surface text-ink">
      {/* Desktop Sidebar */}
      <aside className="hidden w-64 shrink-0 flex-col border-r border-border bg-surface-elevated lg:flex">
        <div className="flex h-16 items-center justify-between border-b border-border px-5">
          <NavLink to="/dashboard">
            <BrandMark />
          </NavLink>
        </div>

        {renderNavLinks()}

        <div className="border-t border-border p-4">
          <div className="mb-3 flex items-center justify-between gap-2 rounded-lg border border-border bg-surface px-3 py-2.5">
            <div className="min-w-0">
              <p className="truncate text-xs font-semibold text-ink">
                {user?.profile.display_name}
              </p>
              <p className="truncate text-[11px] text-ink-muted">
                @{user?.username} · {user?.role === "admin" ? "Admin" : "Author & Reader"}
              </p>
            </div>
            <BookMarked className="h-4 w-4 shrink-0 text-muted-lavender" />
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={toggleTheme}
              className="flex flex-1 items-center justify-center gap-1.5 rounded-lg border border-border bg-surface px-3 py-1.5 text-xs font-medium text-ink-muted transition hover:text-ink"
              aria-label="Toggle color theme"
            >
              {theme === "dark" ? (
                <>
                  <Sun className="h-3.5 w-3.5 text-antique-gold" />
                  Light
                </>
              ) : (
                <>
                  <Moon className="h-3.5 w-3.5 text-muted-lavender" />
                  Dark
                </>
              )}
            </button>
            <button
              type="button"
              onClick={logout}
              className="flex items-center justify-center gap-1.5 rounded-lg border border-border bg-surface px-3 py-1.5 text-xs font-medium text-dusty-rose transition hover:bg-dusty-rose/10"
              aria-label="Sign out"
            >
              <LogOut className="h-3.5 w-3.5" />
              Sign out
            </button>
          </div>
        </div>
      </aside>

      {/* Mobile Header & Drawer */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-border bg-surface-elevated/90 px-4 backdrop-blur lg:hidden">
          <NavLink to="/dashboard">
            <BrandMark />
          </NavLink>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={toggleTheme}
              className="rounded-lg border border-border bg-surface p-2 text-ink-muted hover:text-ink"
              aria-label="Toggle color theme"
            >
              {theme === "dark" ? (
                <Sun className="h-4 w-4 text-antique-gold" />
              ) : (
                <Moon className="h-4 w-4 text-muted-lavender" />
              )}
            </button>
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="rounded-lg border border-border bg-surface p-2 text-ink"
              aria-label="Open navigation menu"
            >
              <Menu className="h-4 w-4" />
            </button>
          </div>
        </header>

        <AnimatePresence>
          {mobileOpen && (
            <div className="fixed inset-0 z-50 flex lg:hidden">
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={() => setMobileOpen(false)}
                className="fixed inset-0 bg-black/60 backdrop-blur-xs"
              />
              <motion.aside
                initial={{ x: -280 }}
                animate={{ x: 0 }}
                exit={{ x: -280 }}
                transition={{ type: "spring", stiffness: 320, damping: 32 }}
                className="relative z-10 flex w-72 flex-col border-r border-border bg-surface-elevated"
              >
                <div className="flex h-14 items-center justify-between border-b border-border px-4">
                  <BrandMark />
                  <button
                    type="button"
                    onClick={() => setMobileOpen(false)}
                    className="rounded-lg p-1.5 text-ink-muted hover:text-ink"
                    aria-label="Close navigation menu"
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>
                {renderNavLinks(() => setMobileOpen(false))}
                <div className="border-t border-border p-4">
                  <button
                    type="button"
                    onClick={() => {
                      setMobileOpen(false);
                      logout();
                    }}
                    className="flex w-full items-center justify-center gap-2 rounded-lg border border-border bg-surface px-3 py-2 text-xs font-medium text-dusty-rose"
                  >
                    <LogOut className="h-3.5 w-3.5" />
                    Sign out
                  </button>
                </div>
              </motion.aside>
            </div>
          )}
        </AnimatePresence>

        {/* Main Workspace Content */}
        <main className="flex-1 overflow-y-auto">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.22 }}
            className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8 lg:py-8"
          >
            <Outlet />
          </motion.div>
        </main>
      </div>
    </div>
  );
}
