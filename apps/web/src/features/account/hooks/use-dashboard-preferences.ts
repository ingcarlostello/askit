import { createContext, useContext } from "react";
import type { PreferencesChange, PreferencesInput } from "../account.types";

export type SavePreferencesOptions = {
  /** The settings to start from while the dashboard couldn't read them (Account's own read). */
  base?: PreferencesInput;
  /** Whether a saved change says so in a toast; a failure always does. */
  isAnnounced?: boolean;
};

type DashboardPreferencesValue = {
  /** Null while the account's settings couldn't be read. */
  preferences: PreferencesInput | null;
  save: (change: PreferencesChange, options?: SavePreferencesOptions) => void;
  isSaving: boolean;
};

// What DashboardPreferences holds for the dashboard under it.
export const DashboardPreferencesContext = createContext<DashboardPreferencesValue | null>(null);

// The account's settings, which Account and the header's switchers change
// (plan, 8.7 and v194): one copy, so a change in one never undoes the other's.
export function useDashboardPreferences(): DashboardPreferencesValue {
  const value = useContext(DashboardPreferencesContext);
  if (value === null) throw new Error("useDashboardPreferences is only for the dashboard");
  return value;
}
