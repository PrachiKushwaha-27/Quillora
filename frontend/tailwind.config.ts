import type { Config } from "tailwindcss";
import typography from "@tailwindcss/typography";

const config: Config = {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        charcoal: {
          950: "#100F12",
          900: "#161419",
          850: "#1D1B21",
          800: "#242129",
          700: "#322E39",
        },
        "warm-cream": "#F4EFE6",
        parchment: "#FAF6EE",
        "muted-lavender": "#9E8FB2",
        "dusty-rose": "#C2858C",
        "antique-gold": "#C8A45D",
        surface: "rgb(var(--nn-surface) / <alpha-value>)",
        "surface-elevated": "rgb(var(--nn-surface-elevated) / <alpha-value>)",
        "surface-muted": "rgb(var(--nn-surface-muted) / <alpha-value>)",
        ink: "rgb(var(--nn-ink) / <alpha-value>)",
        "ink-muted": "rgb(var(--nn-ink-muted) / <alpha-value>)",
        border: "rgb(var(--nn-border) / <alpha-value>)",
      },
      fontFamily: {
        display: ["'Cormorant Garamond'", "Georgia", "serif"],
        serif: ["'Newsreader'", "Georgia", "serif"],
        sans: ["'Plus Jakarta Sans'", "system-ui", "sans-serif"],
      },
      boxShadow: {
        folio: "0 18px 45px -20px rgba(8, 7, 10, 0.55)",
        card: "0 8px 28px -12px rgba(8, 7, 10, 0.32)",
      },
    },
  },
  plugins: [typography],
};

export default config;
