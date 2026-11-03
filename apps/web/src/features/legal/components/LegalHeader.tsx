import { AskitLogo } from "@/components/brand/AskitLogo";
import { LocaleSwitcher } from "@/components/LocaleSwitcher";
import { Link } from "@/i18n/navigation";

// Header of the legal pages: the logo goes back to the home page, and the
// switcher keeps the same document in the other language.
export function LegalHeader() {
  return (
    <header className="flex items-center justify-between gap-3 py-6">
      <Link href="/" className="rounded-md">
        <AskitLogo title="askit" className="h-8.5" />
      </Link>
      <LocaleSwitcher />
    </header>
  );
}
