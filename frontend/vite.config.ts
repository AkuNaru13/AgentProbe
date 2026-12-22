import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "vite";

const api = process.env.AGENTPROBE_API_URL || "http://127.0.0.1:8000";
export default defineConfig(({ mode }) => ({
  ...(mode === "website" && {
    base: "/AgentProbe/",
  }),
  build: {
    minify: true,
    ...(mode === "website"
      ? { outDir: "dist/site", assetsInlineLimit: 0 }
      : {}),
  },
  plugins: [
    react(),
    tailwindcss(),
    {
      name: "marketing-entry",
      apply: () => mode === "website",
      transformIndexHtml: {
        order: "pre",
        handler: (html) =>
          html
            .replace(/<meta (name="description"|property="og:)[^>]+>/g, "")
            .replace("/src/main.tsx", "/src/website-main.tsx"),
      },
    },
  ],
  server: {
    host: "127.0.0.1",
    port: 5173,
    strictPort: true,
    proxy: {
      "/api": {
        target: api,
        changeOrigin: false,
        rewrite: (path) => path.slice(4),
      },
      "/health": api,
    },
  },
}));
