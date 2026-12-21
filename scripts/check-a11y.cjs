const { createRequire } = require("node:module");
const { resolve } = require("node:path");
const load = createRequire(resolve("build/a11y/package.json"));
const { ESLint } = load("eslint");
const plugin = load("eslint-plugin-jsx-a11y");
const lint = new ESLint({
  overrideConfigFile: true,
  overrideConfig: {
    files: ["**/*.tsx"],
    languageOptions: { parser: load("@typescript-eslint/parser") },
    plugins: { "jsx-a11y": plugin },
    rules: plugin.configs.recommended.rules,
  },
});
lint.lintFiles(["frontend/src/App.tsx", "frontend/src/pages/ScenarioEditor.tsx","frontend/src/pages/TraceImporter.tsx"]).then(async results => {
  console.log((await lint.loadFormatter("stylish")).format(results) || "JSX accessibility checks passed.");
  if (results.some(result => result.messages.length)) process.exitCode = 1;
});
