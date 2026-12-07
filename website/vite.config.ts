import { readFileSync } from "node:fs";
import { defineConfig, type Plugin } from "vite";

const escape = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// Claim sentences are written into the page at build time from public/data.json, so the text is present before the script runs.
function claimsIntoHtml(): Plugin {
  return {
    name: "claims-into-html",
    transformIndexHtml(html) {
      const claims: { id: string; text: string }[] = JSON.parse(readFileSync("public/data.json", "utf8")).claims;
      const byId = new Map(claims.map((c) => [c.id, c.text]));
      return html.replace(/<p data-claim="(C\d+)"><\/p>/g, (_m, id: string) => {
        const text = byId.get(id);
        if (text === undefined) throw new Error(`claim ${id} not in data.json`);
        return `<p data-claim="${id}">${escape(text)}</p>`;
      });
    },
  };
}

// SITE_BASE is the path the host serves the site under; Codex sets it at deploy time.
export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [claimsIntoHtml()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
