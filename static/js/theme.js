/**
 * theme.js — Dark / light mode toggle
 * Saves preference in localStorage so it persists across page loads.
 */

(function () {
  const toggle = document.getElementById("themeToggle");
  const icon = toggle?.querySelector(".theme-icon");
  const STORAGE_KEY = "expense-tracker-theme";

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    if (icon) {
      icon.textContent = theme === "dark" ? "☀️" : "🌙";
    }
  }

  // Load saved theme or use system preference
  const saved = localStorage.getItem(STORAGE_KEY);
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  const initial = saved || (prefersDark ? "dark" : "light");
  applyTheme(initial);

  toggle?.addEventListener("click", function () {
    const current = document.documentElement.getAttribute("data-theme");
    const next = current === "dark" ? "light" : "dark";
    applyTheme(next);
    localStorage.setItem(STORAGE_KEY, next);
  });
})();
