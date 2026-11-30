import { PublicTheme } from "./PublicTheme";
import { publicThemeScript } from "./public-theme.helpers";

// Goes first in each public layout (plan, 1.5). On a page load the inline
// script puts the visitor's theme on <html> before anything paints, so a dark
// choice never flashes light; on a move inside the app PublicTheme does it.
// The text is ours and fixed: it reads no input.
export function PublicThemeScript() {
  return (
    <>
      <script dangerouslySetInnerHTML={{ __html: publicThemeScript() }} />
      <PublicTheme />
    </>
  );
}
