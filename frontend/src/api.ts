let csrfToken = "";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/+$/, "");

function resolveApiUrl(input: RequestInfo | URL): RequestInfo | URL {
  if (typeof input !== "string" || !input.startsWith("/") || !API_BASE_URL) return input;
  return `${API_BASE_URL}${input}`;
}

export async function apiFetch(input: RequestInfo | URL, init: RequestInit = {}) {
  const method = (init.method || "GET").toUpperCase();
  const headers = new Headers(init.headers || {});

  if (![ "GET", "HEAD", "OPTIONS", "TRACE" ].includes(method) && csrfToken && !headers.has("X-CSRFToken")) {
    headers.set("X-CSRFToken", csrfToken);
  }

  const response = await fetch(resolveApiUrl(input), {
    ...init,
    headers,
    credentials: "include",
  });

  // The session endpoint returns Django's masked CSRF token in JSON.
  // Keep it in memory because the API and frontend are on separate origins.
  if (response.ok && String(input).includes("/api/auth/session/")) {
    try {
      const data = await response.clone().json();
      if (typeof data.csrf_token === "string") csrfToken = data.csrf_token;
    } catch {
      // Leave the token unchanged if the response is not valid JSON.
    }
  }

  return response;
}
