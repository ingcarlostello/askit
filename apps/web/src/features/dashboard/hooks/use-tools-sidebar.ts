import { createContext, useContext } from "react";

type ToolsSidebarValue = {
  isExpanded: boolean;
  toggle: () => void;
};

// What ToolsSidebarProvider holds for the header's toggle and the side bar.
export const ToolsSidebarContext = createContext<ToolsSidebarValue | null>(null);

// Whether the desktop side bar of tools shows their names (plan, v194).
export function useToolsSidebar(): ToolsSidebarValue {
  const value = useContext(ToolsSidebarContext);
  if (value === null) throw new Error("useToolsSidebar is only for the dashboard's shell");
  return value;
}
