import type { VisitorLogo } from "./visitor.types";

// Where askit.site serves a business's logo (plan, 8.3f): at its version, so
// a new logo gets a new address and browsers may keep each one for good.
export function logoPath({ public_key, version }: VisitorLogo): string {
  return `/logos/${encodeURIComponent(public_key)}?v=${encodeURIComponent(version)}`;
}
