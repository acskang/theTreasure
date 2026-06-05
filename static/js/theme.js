(() => {
  const STORAGE_KEY = "theme";
  const DEFAULT_THEME = "default";
  const THEMES = new Set(["default", "dark"]);
  const root = document.documentElement;

  function normalizeTheme(value) {
    return THEMES.has(value) ? value : DEFAULT_THEME;
  }

  function applyTheme(theme) {
    const nextTheme = normalizeTheme(theme);
    root.setAttribute("data-theme", nextTheme);
    document.querySelectorAll("[data-theme-choice]").forEach((button) => {
      const isActive = button.dataset.themeChoice === nextTheme;
      button.classList.toggle("is-active", isActive);
      button.setAttribute("aria-pressed", isActive ? "true" : "false");
    });
    return nextTheme;
  }

  function getStoredTheme() {
    try {
      return normalizeTheme(window.localStorage.getItem(STORAGE_KEY));
    } catch {
      return DEFAULT_THEME;
    }
  }

  function storeTheme(theme) {
    try {
      window.localStorage.setItem(STORAGE_KEY, theme);
    } catch {
      return;
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    const currentTheme = applyTheme(getStoredTheme());
    storeTheme(currentTheme);
    document.querySelectorAll("[data-theme-choice]").forEach((button) => {
      button.addEventListener("click", () => {
        const nextTheme = applyTheme(button.dataset.themeChoice);
        storeTheme(nextTheme);
      });
    });
  });
})();
