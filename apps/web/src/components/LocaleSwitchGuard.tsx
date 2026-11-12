"use client";

import {
  createContext,
  use,
  useEffect,
  useState,
  type Dispatch,
  type ReactNode,
  type SetStateAction,
} from "react";
import { ConfirmDialog } from "@/components/ui";

type Warning = {
  title: string;
  description: string;
  confirmLabel: string;
  cancelLabel: string;
};

type Guard = {
  isGuarded: boolean;
  confirm: (switchLocale: () => void) => void;
};

const NO_GUARD: Guard = { isGuarded: false, confirm: (switchLocale) => switchLocale() };
const GuardContext = createContext<Guard>(NO_GUARD);
const SetGuardedContext = createContext<Dispatch<SetStateAction<boolean>> | null>(null);

// For a part of the app where a new language loses something on the page, as
// the demo's conversation (plan, 7m): while a page says so, the language
// switcher asks first. A context for this subtree only (rules, 11).
export function LocaleSwitchGuard({ warning, children }: { warning: Warning; children: ReactNode }) {
  const [isGuarded, setGuarded] = useState(false);
  // Wrapped: a function handed to a state setter would run as an updater.
  const [pending, setPending] = useState<{ switchLocale: () => void } | null>(null);
  const guard: Guard = { isGuarded, confirm: (switchLocale) => setPending({ switchLocale }) };

  return (
    <SetGuardedContext value={setGuarded}>
      <GuardContext value={guard}>
        {children}
        <ConfirmDialog
          open={pending !== null}
          {...warning}
          onConfirm={() => {
            setPending(null);
            pending?.switchLocale();
          }}
          onCancel={() => setPending(null)}
        />
      </GuardContext>
    </SetGuardedContext>
  );
}

// For the page: while `isGuarded`, changing the language asks first.
export function useGuardLocaleSwitch(isGuarded: boolean) {
  const setGuarded = use(SetGuardedContext);
  useEffect(() => {
    setGuarded?.(isGuarded);
    return () => setGuarded?.(false);
  }, [setGuarded, isGuarded]);
}

// For the switcher: whether to ask before changing the language, and how.
export function useLocaleSwitchGuard(): Guard {
  return use(GuardContext);
}
