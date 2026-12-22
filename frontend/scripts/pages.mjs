import { readFile, writeFile, mkdir, copyFile } from "node:fs/promises";
const dir = "dist/site";
const base = "https://akunaru13.github.io/AgentProbe/";
const pages = {
  "": [
    "AgentProbe – Local AI-Agent Testing Platform",
    "Import a trace, run deterministic assertions and inspect the evidence behind each verdict on your own machine.",
  ],
  features: [
    "Features | AgentProbe",
    "Explore JSON and CSV trace import, deterministic assertions and local Docker Compose workflows.",
  ],
  pricing: [
    "Pricing | AgentProbe",
    "Self-host the MIT-licensed community edition with no usage fees or license limits.",
  ],
  about: [
    "About | AgentProbe",
    "Learn why AgentProbe makes agent regressions reproducible from recorded evidence.",
  ],
  contact: [
    "Contact | AgentProbe",
    "Ask a question, report a problem or suggest a new AgentProbe workflow.",
  ],
};
function SEO(title, description, url) {
  const image = base + "agentprobe.png";
  return `<title>${title}</title>
    <link rel="canonical" href="${url}">
    <meta name="description" content="${description}">
    <meta property="og:type" content="website">
    <meta property="og:url" content="${url}">
    <meta property="og:title" content="${title}">
    <meta property="og:description" content="${description}">
    <meta property="og:image" content="${image}">
    <meta property="og:image:alt" content="AgentProbe logo">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="${title}">
    <meta name="twitter:description" content="${description}">
    <meta name="twitter:image" content="${image}">`;
}
const template = await readFile(dir + "/index.html", "utf8");
const urls = [];
for (const [slug, [title, description]] of Object.entries(pages)) {
  const path = slug ? slug + "/" : "";
  const url = base + path;
  await mkdir(dir + "/" + path, { recursive: true });
  await writeFile(
    dir + "/" + path + "index.html",
    (slug
      ? template.replace(/<noscript>[\s\S]*?<\/noscript>/, "")
      : template
    ).replace(/<title>.*?<\/title>/, SEO(title, description, url)),
  );
  urls.push(
    `  <url><loc>${url}</loc><lastmod>${new Date().toISOString().slice(0, 10)}</lastmod></url>`,
  );
}
await writeFile(
  dir + "/sitemap.xml",
  `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.join("\n")}
</urlset>\n`,
);
await copyFile("../robots.txt", dir + "/robots.txt");
