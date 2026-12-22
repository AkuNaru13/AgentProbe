import { readFileSync } from "node:fs";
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
    {
      name: "landing-template",
      configureServer(server) {
        // Route explicit index requests through Vite, too.
        server.middlewares.use((req, _res, next) => {
          if (req.url?.split("?")[0] === "/index.html")
            req.url = req.url.replace("/index.html", "/");
          next();
        });
      },
      transformIndexHtml: {
        order: "pre",
        handler(bootstrap) {
          return readFileSync("public/index.html", "utf8")
            .replace("<!-- app-entry -->", bootstrap)
            .replace('<div id="root">', '<div id="root"><noscript>')
            .replace("</main>", "</main></noscript>");
        },
      },
    },
    {
      name: "local-crawl-files",
      apply: () => mode !== "website",
      configureServer(server) {
        for (const file of ["robots.txt", "sitemap.xml"]) {
          server.middlewares.use("/" + file, (_req, res) => {
            res.setHeader(
              "Content-Type",
              file === "robots.txt" ? "text/plain" : "application/xml",
            );
            res.end(readFileSync("../" + file));
          });
        }
      },
      generateBundle() {
        for (const fileName of ["robots.txt", "sitemap.xml"]) {
          this.emitFile({
            type: "asset",
            fileName,
            source: readFileSync("../" + fileName),
          });
        }
      },
    },
    tailwindcss(),
    {
      name: "marketing-entry",
      apply: () => mode === "website",
      transformIndexHtml: {
        order: "pre",
        handler: (html) =>
          html
            .replace(
              /<meta (name="description"|name="twitter:|property="og:)[^>]+>/g,
              "",
            )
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
