"use client";

import { useClerk, useUser } from "@clerk/nextjs";
import Image from "next/image";
import { useTranslations } from "next-intl";
import { Button, Card, Skeleton } from "@/components/ui";

// Clerk's profile (design 2j): the photo, name and email the account signs in
// with, and Clerk's own screens to change them, in a modal that wears Askit's
// tokens (ClerkLocalizedProvider). In the browser, so it shows a change made
// there at once.
export function ProfileCard() {
  const t = useTranslations("account.profile");
  const { user } = useUser();
  const { openUserProfile } = useClerk();
  const email = user?.primaryEmailAddress?.emailAddress;

  return (
    <Card aria-labelledby="profile-title" className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h2 id="profile-title" className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("subtitle")}</p>
      </div>
      {user ? (
        <div className="flex min-w-0 items-center gap-3">
          {/* Clerk's own image service, so Next's optimizer isn't needed. */}
          <Image
            src={user.imageUrl}
            alt=""
            width={56}
            height={56}
            unoptimized
            className="size-14 shrink-0 rounded-full bg-control"
          />
          <div className="flex min-w-0 flex-col">
            {user.fullName && <p className="truncate text-body">{user.fullName}</p>}
            {email && <p className="truncate text-body-sm text-fg-muted">{email}</p>}
          </div>
        </div>
      ) : (
        <div className="flex items-center gap-3">
          <Skeleton className="size-14 shrink-0" />
          <div className="flex flex-1 flex-col gap-2">
            <Skeleton className="h-4.5 w-1/2" />
            <Skeleton className="h-4 w-2/3" />
          </div>
        </div>
      )}
      <Button variant="secondary" onClick={() => openUserProfile()} disabled={!user} className="self-start">
        {t("edit")}
      </Button>
    </Card>
  );
}
