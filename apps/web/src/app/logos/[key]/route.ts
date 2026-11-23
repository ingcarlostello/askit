import type { NextRequest } from "next/server";
import { logoErrorStatus, logoHeaders } from "@/features/widget/widget.helpers";
import { getLogo } from "@/features/widget/widget.service";
import { getClientIp } from "@/utils/client-ip.utils";

// A business's logo at askit.site/logos/<key>?v=<version> (plan, 8.3f), on its
// link's page and in its widget's window. Read from the API through our
// server, with the visitor's IP (ADR 0008): visitors never reach the API.
export async function GET(request: NextRequest, { params }: RouteContext<"/logos/[key]">) {
  const { key } = await params;
  const result = await getLogo(key, request.nextUrl.searchParams.get("v"), getClientIp(request.headers));
  if (!result.ok) {
    return new Response(null, { status: logoErrorStatus(result.error.code), headers: { "Cache-Control": "no-store" } });
  }

  const logo = result.value;
  const headers = logoHeaders(logo.headers.get("content-type"), logo.headers.get("cache-control"));
  if (headers === null) return new Response(null, { status: 502, headers: { "Cache-Control": "no-store" } });
  return new Response(logo.body, { headers });
}
