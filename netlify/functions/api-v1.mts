/**
 * Live read-only v1 resources. Invented fixtures only. Not PHI.
 * stats and drugs read dosevault_synthetic when the reader URL is set.
 * Otherwise they serve the catalog baked at build time.
 * OpenAPI stays a file. Patient rows are not served.
 */
import formulary from "./generated/formulary.json";
import openapi from "./generated/openapi.json";
import stats from "./generated/stats.json";
import { readDrugs, readStats, readerUrl, refusalReason } from "../../lib/synthetic-db.mjs";

type Resource = "stats" | "drugs" | "openapi";

const NOTICE = "Invented generics. Not real INNs or marketed products. Not PHI.";
const PUBLIC_CACHE = "public, max-age=60";

function resourceFromPath(pathname: string): Resource | null {
  const path = pathname.replace(/\/+$/, "") || "/";
  switch (path) {
    case "/api/v1/stats.json":
      return "stats";
    case "/api/v1/drugs.json":
      return "drugs";
    case "/api/v1/openapi.yaml":
      return "openapi";
    default:
      return null;
  }
}

function drugsDocument() {
  const items = formulary.items;
  return {
    resource: "DrugCatalog",
    synthetic: true,
    notice: NOTICE,
    count: items.length,
    items,
  };
}

function headers(contentType: string, cacheControl = "no-store"): HeadersInit {
  return {
    "Content-Type": contentType,
    "X-Synthetic": "true",
    "Cache-Control": cacheControl,
  };
}

function jsonResponse(body: unknown, status: number, cacheControl = "no-store") {
  return new Response(JSON.stringify(body), {
    status,
    headers: headers("application/json; charset=utf-8", cacheControl),
  });
}

function unavailable() {
  return jsonResponse(
    {
      synthetic: true,
      error: "Unavailable",
      notice: "Read-only synthetic resources only. Not PHI.",
    },
    503,
  );
}

async function liveBody(resource: Exclude<Resource, "openapi">): Promise<{ body: string; cacheControl: string }> {
  const url = readerUrl();
  if (!url) {
    if (resource === "stats") {
      return { body: JSON.stringify(stats), cacheControl: "no-store" };
    }
    return { body: JSON.stringify(drugsDocument()), cacheControl: "no-store" };
  }
  if (refusalReason(url)) return Promise.reject(unavailable());
  try {
    const document = resource === "stats" ? await readStats(url) : await readDrugs(url);
    return { body: JSON.stringify(document), cacheControl: PUBLIC_CACHE };
  } catch (error) {
    if (error instanceof Response) throw error;
    throw unavailable();
  }
}

export default async (req: Request) => {
  const resource = resourceFromPath(new URL(req.url).pathname);
  if (!resource) {
    return jsonResponse(
      {
        synthetic: true,
        error: "Not found",
        notice: "Read-only synthetic resources only. Not PHI.",
      },
      404,
    );
  }

  if (req.method !== "GET" && req.method !== "HEAD") {
    return jsonResponse(
      {
        synthetic: true,
        error: "Method not allowed",
        notice: "This API is read-only.",
      },
      405,
    );
  }

  if (resource === "openapi") {
    return new Response(req.method === "HEAD" ? null : openapi.yaml, {
      status: 200,
      headers: headers("application/yaml; charset=utf-8"),
    });
  }

  try {
    const payload = await liveBody(resource);
    return new Response(req.method === "HEAD" ? null : payload.body, {
      status: 200,
      headers: headers("application/json; charset=utf-8", payload.cacheControl),
    });
  } catch (error) {
    if (error instanceof Response) return error;
    return unavailable();
  }
};

export const config = {
  path: ["/api/v1/stats.json", "/api/v1/drugs.json", "/api/v1/openapi.yaml"],
};
