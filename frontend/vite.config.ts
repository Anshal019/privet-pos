import { defineConfig } from "vite";
export default defineConfig({
  base: "/ui/",
  build: { outDir: "../src/private_pos/static", emptyOutDir: true },
});
