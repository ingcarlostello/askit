import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";

// askit.site/widget.js (plan, 8.3g): the widget's loader, one small script for
// businesses' sites, built into public/ before Next.js builds (`prebuild`, which
// CI and Vercel run). Git and ESLint ignore the file it writes.
export default defineConfig({
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
  },
  // public/ is where the script goes, not something to copy.
  publicDir: false,
  build: {
    outDir: "public",
    emptyOutDir: false,
    copyPublicDir: false,
    modulePreload: false,
    // Browsers a business's visitors may still use.
    target: "es2019",
    rollupOptions: {
      input: fileURLToPath(new URL("./src/features/widget/loader/loader.ts", import.meta.url)),
      // One script that runs at once and leaves no global name behind.
      output: { format: "iife", entryFileNames: "widget.js" },
    },
  },
});
