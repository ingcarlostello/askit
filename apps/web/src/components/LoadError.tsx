"use client";

import { useRouter } from "next/navigation";
import { Button, Card } from "@/components/ui";

// A page whose data the API couldn't send: say so plainly and offer to load it
// again. Each feature brings its own words.
export function LoadError({ message, retryLabel }: { message: string; retryLabel: string }) {
  const router = useRouter();

  return (
    <Card>
      <div
        role="alert"
        className="flex flex-col items-start gap-3 rounded-md border-l-3 border-danger bg-control px-4 py-3"
      >
        <p className="text-body-sm">{message}</p>
        <Button variant="secondary" on="inset" onClick={() => router.refresh()}>
          {retryLabel}
        </Button>
      </div>
    </Card>
  );
}
