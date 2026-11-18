import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Dev: proxy de /api y /media al backend — un solo origen, cero CORS
// (RESEARCH Pattern 5, vite.dev/config/server-options.html).
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": "http://localhost:8000",
      "/media": "http://localhost:8000",
    },
  },
});
