import type { MetadataRoute } from "next";

// Brand kit v1 (plan 1.4). No description: the manifest has one language,
// and every visible text in Askit exists in both.
export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Askit",
    short_name: "Askit",
    start_url: "/",
    display: "standalone",
    background_color: "#e4e4e4",
    theme_color: "#e4e4e4",
    icons: [
      { src: "/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icon-512.png", sizes: "512x512", type: "image/png" },
      { src: "/icon-maskable-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  };
}
