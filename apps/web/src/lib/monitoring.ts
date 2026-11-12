import type { BrowserOptions, NodeOptions } from "@sentry/nextjs";
import { publicEnv } from "./public-env";
import { scrubBreadcrumb, scrubEvent } from "./monitoring.helpers";

// Sentry's settings, the same in the browser and on the server (rules, 15):
// unexpected errors only, with nothing about the person or what they asked.
// No tracing, Replay or logs.
export const SENTRY_OPTIONS = {
  dsn: publicEnv.NEXT_PUBLIC_SENTRY_DSN,
  environment: publicEnv.NEXT_PUBLIC_SENTRY_ENVIRONMENT,
  dataCollection: {
    userInfo: false,
    cookies: false,
    httpHeaders: false,
    httpBodies: [],
    urlQueryParams: false,
    graphQL: { document: false, variables: false },
    genAI: { inputs: false, outputs: false },
    mcp: { inputs: false, outputs: false },
    databaseQueryData: false,
    queues: false,
    stackFrameVariables: false,
  },
  beforeSend: scrubEvent,
  beforeBreadcrumb: scrubBreadcrumb,
  beforeSendLog: () => null,
} satisfies BrowserOptions & NodeOptions;
