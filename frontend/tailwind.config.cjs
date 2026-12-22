module.exports = {
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        pass: "var(--pass)",
        fail: "var(--fail)",
        unknown: "var(--unknown)",
        positive: "var(--positive)",
        negative: "var(--negative)",
        warning: "var(--warning)",
        "agentpro-blue": "#0f172a",
        "agentpro-teal": "#14b8a6",
        "agentpro-gray-light": "#f8f9fa",
        "agentpro-gray-dark": "#111827",
      },
      fontSize: {
        xs: ["0.75rem", "1.125rem"],
        sm: ["0.875rem", "1.25rem"],
        base: ["1rem", "1.5rem"],
        lg: ["1.125rem", "1.625rem"],
        xl: ["1.25rem", "1.75rem"],
      },
      keyframes: {
        "fade-in": {
          from: { opacity: "0", transform: "translateY(4px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
        "slide-up": {
          from: { opacity: "0", transform: "translateY(8px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "fade-in": "fade-in 160ms ease-out",
        "slide-up": "slide-up 200ms ease-out",
      },
    },
  },
};
