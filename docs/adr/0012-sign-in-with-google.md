# ADR 0012: Sign in with Google through Clerk

- **Status:** accepted (plan, Phase 10; approved by Carlos on 2026-11-30)
- **Date:** 2026-11-30

## Context

People sign in to Askit with Clerk's own components, `<SignIn />` and `<SignUp />`, on the web's pages (ADR 0004), by email with a code or a password. Development has offered Google since 4e, with Clerk's shared credentials, its default. Production has had it off since 2026-11-04 (plan, v44), and 7j (2026-11-11) kept it off when sign-ups opened, until the policies named it.

Carlos asks for Google in both instances, "Gmail for now" (2026-11-30).

What the rest of the system already assumes:

- **The API trusts only Clerk's session token** (rules 8). The user is its `sub`; the `email` claim is the primary address; `fva` says how long ago a first factor was verified.
- **Everything an account owns hangs on the Clerk id:** the accounts row and its tombstone, Polar's customer (its external id), the demo's daily count and comp in `DASHBOARD_OWNER_IDS` (ADR 0010, 0011).
- **Deleting an account needs a first factor from the last 10 minutes** (ADR 0011), and Clerk asks the person to reverify otherwise.
- **Production needs Askit's own Google OAuth client:** Clerk's shared credentials work only in development.

## Decision

- **Google is a Clerk social connection,** shown by Clerk's components on the pages that exist. No custom flow, no new route, no Google SDK in the web and no change in the API: the token, its claims and every check stay the same whatever the way in.
- **Google proves who the person is, nothing else.** Clerk asks for `openid`, `email` and `profile`; Askit calls no Google API and keeps no Google token. No Google One Tap.
- **Production uses a Web OAuth client of Askit's own Google Cloud project,** owned by Carlos. Its secret lives only in Clerk, pasted in Clerk's dashboard: never in the repo, an app's variables or a chat.
- **One address, one account.** Clerk links a Google sign-in to the user with the same verified address and signs it in. Both sides are verified: Askit's sign-up verifies the address with a code, and Google returns verified addresses. A different address is a different account.
- **Deleting an account still needs a recent first factor** (ADR 0011). Clerk never reverifies with Google, so an account with only Google confirms with a code sent to its address. Both instances keep email codes on for that.
- **Production shows Google's account chooser every time,** and blocks subaddresses, Clerk's default.
- **The policies name Google sign-in before it's on in production,** as 7j asked: the merge puts the texts on askit.site, then Google is turned on.

## Alternatives considered

- **A custom flow with `useSignIn` / `useSignUp`.** Full control of the button, but it rebuilds what the components already do with the tokens: Google's return, the move from sign-in to sign-up for a new person, and the consent step after Google.
- **Google One Tap.** One click, but it loads Google's script on every public page, which today load nothing from Clerk (v189), and tells Google about the visit before the person chooses anything.
- **No linking: an account per way in.** A person who signed up and paid by email, then tries Google, would land in an empty account with no subscription. Linking doesn't widen who can reach an account: whoever controls the inbox can already sign in with a code.
- **Clerk's shared credentials in production.** Clerk doesn't allow them.
- **Reverifying with Google.** Clerk doesn't support it.

## Consequences

- **No API code changes.** Only Clerk's settings, Clerk's texts in `messages/*.json` and the legal texts change.
- **An account with only Google confirms its deletion with a code to its address,** past 10 minutes from signing in. Clerk counts a Google sign-in as a first factor in `fva` (measured in 10a: `[1, -1]` a minute after it), so before that it deletes itself without reverifying, like an email account.
- **A Google sign-up gets no password,** though both instances require one at an email sign-up, and Clerk keeps Google's name and photo (measured in 10a).
- **Email codes can't be turned off while Google is on:** an account with only Google couldn't reverify, so it couldn't delete itself.
- **Development's legal consent is on, as production's,** so Google's consent step can be tried before production.
- **Google Cloud is one more place to keep** (`DEPLOYMENT.md`):
  - Google deletes an OAuth client unused for six months;
  - a new secret is made in Google and pasted in Clerk;
  - until Google verifies the brand, its screen names `clerk.askit.site`, and the verification needs `askit.site` in Google Search Console.
- **Another provider** (Microsoft, Apple) follows the same path: a Clerk connection, its own OAuth app and a line in the policies.
