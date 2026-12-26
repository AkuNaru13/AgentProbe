let theme;
try {
  theme = localStorage.getItem("tracevouch.theme");
} catch {}
const dark = theme === "dark" || (!theme && matchMedia("(prefers-color-scheme: dark)").matches);
document.documentElement.dataset.theme = dark ? "dark" : "light";
document.documentElement.classList.toggle("dark", dark);
