import { useTranslations } from "next-intl";
import { appIcons, buttonStyles, type AppIconName } from "@/components/ui";
import { contactHref } from "./visitor.helpers";
import type { ContactChannel } from "./visitor.types";

const ICONS = {
  whatsapp: "conversations",
  phone: "phone",
  email: "email",
  url: "external",
} as const satisfies Record<ContactChannel["kind"], AppIconName>;

// The business's channel as a button under a "not in the documents" reply
// (design 2e): WhatsApp, a call, an email or its page. Nothing for a value
// that isn't one of them; the reply's sentence still names the channel.
export function ContactAction({ contact }: { contact: ContactChannel }) {
  const t = useTranslations("link.contact");
  const href = contactHref(contact);
  if (href === null) return null;
  const Icon = appIcons[ICONS[contact.kind]];
  // A page or WhatsApp opens beside the chat, so it stays.
  const isWeb = href.startsWith("https:");

  return (
    <a
      href={href}
      target={isWeb ? "_blank" : undefined}
      rel={isWeb ? "noopener noreferrer" : undefined}
      className={buttonStyles()}
    >
      <Icon size={16} aria-hidden />
      {t(contact.kind)}
    </a>
  );
}
