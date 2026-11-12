import { notFound } from "next/navigation";

// It never renders a page, so there's no navigation to it worth checking for
// instant UI (and Next can't check it: notFound() always stops the render).
export const instant = false;

// Any address under a language that no page answers: the 404 in that language
// (./not-found.tsx), not Next's own in English.
export default function UnknownPage() {
  notFound();
}
