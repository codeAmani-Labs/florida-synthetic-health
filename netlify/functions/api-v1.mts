/**
 * Live read-only v1 resources. Invented fixtures only. Not PHI.
 * Same paths and fields as the static JSON under site/api/v1.
 */
import formulary from "./generated/formulary.json";
import openapi from "./generated/openapi.json";
import stats from "./generated/stats.json";

type Resource = "stats" | "drugs" | "openapi";

const NOTICE = "Invented generics. Not real INNs or marketed products. Not PHI.";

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

function payloadFor(resource: Resource): { body: string; contentType: string } {
  switch (resource) {
    case "stats":
      return {
        body: JSON.stringify(stats),
        contentType: "application/json; charset=utf-8",
      };
    case "drugs":
      return {
        body: JSON.stringify(drugsDocument()),
        contentType: "application/json; charset=utf-8",
      };
    case "openapi":
      return {
        body: openapi.yaml,
        contentType: "application/yaml; charset=utf-8",
      };
    default: {
      const exhaustive: never = resource;
      return exhaustive;
    }
  }
}

function headers(contentType: string): HeadersInit {
  return {
    "Content-Type": contentType,
    "X-Synthetic": "true",
    "Cache-Control": "no-store",
  };
}

export default async (req: Request) => {
  const resource = resourceFromPath(new URL(req.url).pathname);
  if (!resource) {
    return new Response(
      JSON.stringify({
        synthetic: true,
        error: "Not found",
        notice: "Read-only synthetic resources only. Not PHI.",
      }),
      { status: 404, headers: headers("application/json; charset=utf-8") },
    );
  }

  if (req.method !== "GET" && req.method !== "HEAD") {
    return new Response(
      JSON.stringify({
        synthetic: true,
        error: "Method not allowed",
        notice: "This API is read-only.",
      }),
      { status: 405, headers: headers("application/json; charset=utf-8") },
    );
  }

  const payload = payloadFor(resource);
  return new Response(req.method === "HEAD" ? null : payload.body, {
    status: 200,
    headers: headers(payload.contentType),
  });
};

export const config = {
  path: ["/api/v1/stats.json", "/api/v1/drugs.json", "/api/v1/openapi.yaml"],
};
