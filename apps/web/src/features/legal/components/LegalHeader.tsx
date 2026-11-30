import { AskitLogo } from "@/components/brand/AskitLogo";
import { LocaleSwitcher } from "@/components/LocaleSwitcher";
import { ThemeToggle } from "@/components/theme/ThemeToggle";
import { Link } from "@/i18n/navigation";

// Header of the legal pages: the logo goes back to the home page, and the
// switcher keeps the same document in the other language; the toggle
// switches light and dark.
export function LegalHeader() {
  return (
    <header className="flex items-center justify-between gap-3 py-6">
      <Link href="/" className="rounded-md">
        <AskitLogo title="askit" className="h-8.5" />
      </Link>
      <div className="flex items-center gap-2">
        <LocaleSwitcher />
        <ThemeToggle />
      </div>
    </header>
  );
}
