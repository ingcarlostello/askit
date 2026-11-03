import { cx } from "@/lib/cx";

// Brand kit v1 (plan 1.4): "Bot burbuja" symbol plus the "askit" wordmark,
// outlined. Ink parts use the text color; the visor is always lime.
const WORDMARK_PATH =
  "M9.32 0.36C13.17 0.36 14.99 -1.37 15.92 -3.17H16V0H20.4V-15.31C20.4 -19.85 17.04 -22.77 11.54 -22.77C5.96 -22.77 2.35 -19.77 2.14 -15.52H6.51C6.68 -17.57 8.63 -19.11 11.48 -19.11C14.31 -19.11 15.98 -17.55 15.98 -15.39V-15.2C15.98 -13.57 14.59 -13.61 10.4 -13.11C5.86 -12.58 1.59 -11.48 1.59 -6.38C1.59 -1.92 4.88 0.36 9.32 0.36ZM10.23 -3.23C7.63 -3.23 6.03 -4.38 6.03 -6.3C6.03 -8.56 8.22 -9.43 10.66 -9.79C13.02 -10.13 15.39 -10.49 16 -10.97V-8.35C16 -5.6 14.16 -3.23 10.23 -3.23Z M33.05 0.53C38.25 0.53 42.06 -2.09 42.06 -6.34C42.06 -9.58 40.07 -11.52 35.71 -12.49L31.91 -13.34C29.9 -13.81 28.69 -14.71 28.69 -16.22C28.69 -17.93 30.3 -19.28 32.84 -19.28C35.48 -19.28 37.21 -17.69 37.26 -15.52H41.53C41.4 -20.02 37.81 -22.81 32.77 -22.81C27.66 -22.81 24.23 -20.08 24.23 -16.13C24.23 -12.81 26.43 -10.68 30.64 -9.75L34.34 -8.92C36.26 -8.5 37.55 -7.61 37.55 -6.09C37.55 -4.31 35.8 -3.02 32.96 -3.02C30.07 -3.02 28.38 -4.38 28.12 -6.79H23.73C24.04 -1.94 27.93 0.53 33.05 0.53Z M45.34 0H49.8V-7.84L52.06 -10.04L60.07 0H65.55L55.46 -12.73L64.91 -22.32H59.38L49.86 -12.79H49.8V-31.5H45.34Z M67.27 0H71.73V-22.32H67.27ZM69.49 -26.17C71.07 -26.17 72.32 -27.38 72.32 -28.9C72.32 -30.44 71.07 -31.65 69.49 -31.65C67.9 -31.65 66.68 -30.44 66.68 -28.9C66.68 -27.38 67.9 -26.17 69.49 -26.17Z M87.25 -22.32H82.73V-28.41H78.25V-22.32H74.31V-18.65H78.25V-5.33C78.25 -1.73 80.25 0 84.44 0H87.25V-3.68H85.07C83.3 -3.68 82.73 -4.25 82.73 -5.9V-18.65H87.25Z";

function BotSymbol() {
  return (
    <>
      <path d="M24 6V11" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" />
      <circle cx="24" cy="5" r="3.5" className="fill-lime" stroke="currentColor" strokeWidth="2" />
      <path
        d="M15 11h18a9 9 0 0 1 9 9v10a9 9 0 0 1-9 9H18l-7 6v-7.2A9 9 0 0 1 6 30V20a9 9 0 0 1 9-9Z"
        fill="none"
        stroke="currentColor"
        strokeWidth="3.5"
        strokeLinejoin="round"
      />
      <rect x="12" y="18" width="24" height="13" rx="6.5" className="fill-lime" stroke="currentColor" strokeWidth="2" />
      <circle cx="19" cy="24.5" r="2.5" fill="currentColor" />
      <circle cx="29" cy="24.5" r="2.5" fill="currentColor" />
    </>
  );
}

type AskitLogoProps = {
  /** "horizontal" is the main logo; "symbol" is the bot alone. */
  variant?: "horizontal" | "symbol";
  /** Accessible name; leave empty when a nearby text already names it. */
  title?: string;
  className?: string;
};

export function AskitLogo({ variant = "horizontal", title, className }: AskitLogoProps) {
  const isSymbol = variant === "symbol";
  return (
    <svg
      viewBox={isSymbol ? "0 0 48 48" : "0 0 145.67 48"}
      role={title ? "img" : undefined}
      aria-label={title}
      aria-hidden={title ? undefined : true}
      className={cx("block w-auto text-fg", className)}
    >
      <BotSymbol />
      {!isSymbol && <path transform="translate(58.41 40.75)" d={WORDMARK_PATH} fill="currentColor" />}
    </svg>
  );
}
