import { readFileSync } from "node:fs";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "vite";

const api = process.env.AGENTPROBE_API_URL || "http://127.0.0.1:8000";
const headers = {
  "Content-Security-Policy": [
    "default-src 'self'",
    "script-src 'self'",
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data:",
    "font-src 'self'",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "frame-ancestors 'none'",
  ].join("; "),
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "strict-origin-when-cross-origin",
};

export default defineConfig(({ mode }) => ({
  ...(mode === "website" && {
    base: "/AgentProbe/",
  }),
  optimizeDeps: {
    rolldownOptions: { output: { minify: true } },
  },
  build: {
    cssMinify: true,
    minify: true,
    ...(mode === "website"
      ? { outDir: "dist/site", assetsInlineLimit: 0 }
      : {}),
  },
  plugins: [
    react(),
    {
      // Serve React Refresh as a module without granting inline script execution.
      name: "external-react-refresh",
      apply: "serve",
      configureServer(server) {
        server.middlewares.use("/@local-refresh.js", (_req, res) => {
          res.setHeader("Content-Type", "text/javascript");
          res.end(react.preambleCode.replace("__BASE__", "/"));
        });
      },
      transformIndexHtml: {
        order: "post",
        handler: (html) =>
          html.replace(
            `<script type="module">${react.preambleCode.replace("__BASE__", "/")}</script>`,
            '<script type="module" src="/@local-refresh.js"></script>',
          ),
      },
    },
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
  preview: { headers },
  server: {
    headers,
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
