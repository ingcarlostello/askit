"use client";

import { type ReactNode, useCallback, useMemo, useState } from "react";
import { ToolsSidebarContext } from "../hooks/use-tools-sidebar";

// Whether the desktop side bar of tools is wide, with their names, or narrow,
// icons only (plan, v194). It starts narrow and stays as left while moving
// through the dashboard; a reload starts narrow again, since nothing of it is
// kept in the browser (rules, 11).
export function ToolsSidebarProvider({ children }: { children: ReactNode }) {
  const [isExpanded, setIsExpanded] = useState(false);
  const toggle = useCallback(() => setIsExpanded((wasExpanded) => !wasExpanded), []);
  const value = useMemo(() => ({ isExpanded, toggle }), [isExpanded, toggle]);

  return <ToolsSidebarContext value={value}>{children}</ToolsSidebarContext>;
}
