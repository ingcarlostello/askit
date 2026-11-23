// A color as "#rrggbb", the only form the API keeps (a widget's color, 8.3).
export function isHexColor(value: string): boolean {
  return /^#[0-9a-f]{6}$/i.test(value);
}

// A color as someone types it, "#rrggbb" or "rrggbb" in either case, as the
// API keeps it: "#rrggbb" in lowercase. null for anything else.
export function typedHexColor(text: string): string | null {
  const hex = text.trim().replace(/^#/, "");
  return /^[0-9a-f]{6}$/i.test(hex) ? `#${hex.toLowerCase()}` : null;
}

// Whether a color being typed can still become one: "#c7f" can, "#c7g" can't.
export function isPartialHexColor(text: string): boolean {
  return /^#?[0-9a-f]{0,6}$/i.test(text.trim());
}

// WCAG's relative luminance of a "#rrggbb" color, from 0 (black) to 1 (white).
function relativeLuminance(hex: string): number {
  const [red = 0, green = 0, blue = 0] = [1, 3, 5].map((start) => {
    const channel = Number.parseInt(hex.slice(start, start + 2), 16) / 255;
    return channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

// Black or white on a "#rrggbb" background, whichever has the higher WCAG
// contrast with it: at least 4.5:1 either way.
export function readableOn(hex: string): "black" | "white" {
  const luminance = relativeLuminance(hex);
  return (luminance + 0.05) / 0.05 >= 1.05 / (luminance + 0.05) ? "black" : "white";
}
