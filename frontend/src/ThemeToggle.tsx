import { notify } from "./notify";
import { useState } from "react";

export default function ThemeToggle() {
  const [dark, setDark] = useState(
    () => document.documentElement.dataset.theme === "dark",
  );
  function toggle() {
    const theme = dark ? "light" : "dark";
    const root = document.documentElement;
    root.dataset.theme = theme;
    root.classList.toggle("dark", !dark);
    setDark(!dark);
    notify(dark ? "Light mode on" : "Dark mode on");
    try {
      localStorage.setItem("tracevouch.theme", theme);
    } catch {
      // The current tab still works when storage is disabled.
    }
  }
  return (
    <button
      className="btn btn-circle btn-sm"
      aria-label="Toggle dark mode"
      aria-pressed={dark}
      title={dark ? "Use light mode" : "Use dark mode"}
      onClick={toggle}
    >
      <svg
        aria-hidden="true"
        width="18"
        height="18"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinecap="round"
      >
        {dark ? (
          <>
            <circle cx="12" cy="12" r="4" />
            <path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1" />
          </>
        ) : (
          <path d="M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z" />
        )}
      </svg>
    </button>
  );
}
