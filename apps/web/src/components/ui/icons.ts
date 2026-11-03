import {
  Activity,
  ArrowRight,
  Bell,
  Bot,
  CircleQuestionMark,
  Code,
  CreditCard,
  Download,
  File,
  Headphones,
  LayoutGrid,
  Menu,
  MessageCircle,
  Search,
  SlidersHorizontal,
  Sparkles,
  Upload,
  User,
  X,
  type LucideIcon,
} from "lucide-react";

// Icons in use (plan 1.3). Lucide line icons: 24 viewBox, 2px stroke, round
// caps and joins, no fill, color from currentColor. Sizes: 13–16 next to
// text, 18 in icon buttons, 20–22 in the bottom bar and the menu button.
export const appIcons = {
  overview: LayoutGrid,
  documents: File,
  conversations: MessageCircle,
  assistant: Bot,
  widget: Code,
  test: Sparkles,
  uncovered: CircleQuestionMark,
  usage: Activity,
  billing: CreditCard,
  account: User,
  support: Headphones,
  notifications: Bell,
  menu: Menu,
  close: X,
  send: ArrowRight,
  upload: Upload,
  download: Download,
  search: Search,
  filters: SlidersHorizontal,
} satisfies Record<string, LucideIcon>;

export type AppIconName = keyof typeof appIcons;
