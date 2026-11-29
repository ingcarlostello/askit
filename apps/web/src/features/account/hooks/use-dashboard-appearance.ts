import { createContext, useContext } from "react";
import type { Appearance } from "../account.types";

type DashboardAppearanceValue = {
  appearance: Appearance;
  setAppearance: (appearance: Appearance) => void;
};

// What DashboardAppearance holds for the pages under it.
export const DashboardAppearanceContext = createContext<DashboardAppearanceValue | null>(null);

// The dashboard's theme and card shadow, which Account shows at once (design
// 2j). Null outside the dashboard.
export function useDashboardAppearance(): DashboardAppearanceValue | null {
  return useContext(DashboardAppearanceContext);
}
