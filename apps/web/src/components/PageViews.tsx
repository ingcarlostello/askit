import { Analytics } from "@vercel/analytics/next";

// Vercel Web Analytics, page views only: the Hobby plan doesn't record custom
// events. Every part's layout adds it except a business's link (plan, 8.2),
// whose page loads none.
export function PageViews() {
  return <Analytics />;
}
