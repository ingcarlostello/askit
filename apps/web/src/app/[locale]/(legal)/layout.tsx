import { setRequestLocale } from "next-intl/server";
import { LandingFooter } from "@/features/landing/components/LandingFooter";
import { LegalHeader } from "@/features/legal/components/LegalHeader";

// Frame shared by the legal pages: logo and language switcher on top, the
// landing's footer below.
export default async function LegalLayout({ children, params }: LayoutProps<"/[locale]">) {
  const { locale } = await params;
  setRequestLocale(locale);

  return (
    <div className="flex-1 bg-control pr-[max(20px,env(safe-area-inset-right))] pl-[max(20px,env(safe-area-inset-left))]">
      <div className="mx-auto max-w-300">
        <LegalHeader />
        <main className="pb-16">{children}</main>
        <LandingFooter />
      </div>
    </div>
  );
}
