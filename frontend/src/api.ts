export async function apiFetch(input: RequestInfo | URL, init: RequestInit = {}) {
  const method = (init.method || "GET").toUpperCase();
  const headers = new Headers(init.headers || {});
  if (!["GET", "HEAD", "OPTIONS", "TRACE"].includes(method)) {
    const cookie = document.cookie.split("; ").find((part) => part.startsWith("csrftoken="));
    const token = cookie ? decodeURIComponent(cookie.slice("csrftoken=".length)) : "";
    if (token && !headers.has("X-CSRFToken")) headers.set("X-CSRFToken", token);
  }
  return fetch(input, {
    ...init,
    headers,
    credentials: init.credentials || "same-origin",
  });
}
