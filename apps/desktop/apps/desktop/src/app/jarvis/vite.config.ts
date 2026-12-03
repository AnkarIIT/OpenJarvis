import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  root: "apps/desktop/src/app/jarvis",
  build: {
    outDir: "dist",
    emptyOutDir: false,
  },
});
