import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      "@theme-new": "W:/yunyuansheng/theme-new.css"
    }
  },
  server: {
    port: 5173,
    fs: {
      allow: ["W:/categroy/latex", "W:/yunyuansheng"]
    },
    proxy: {
      "/api": "http://127.0.0.1:8000"
    }
  }
});
