export const key = () => sessionStorage.getItem("apiKey") || "dev-secret-token";
export function forget() {
  sessionStorage.removeItem("jwt");
  sessionStorage.removeItem("apiKey");
}
export async function api(path: string, method = "GET", body?: unknown) {
  const token = sessionStorage.getItem("jwt");
  if (!token) throw Error("Login required");
  const r = await fetch("/api" + path, {
    method,
    headers: {
      "X-API-KEY": key(),
      Authorization: "Bearer " + token,
      ...(body ? { "Content-Type": "application/json" } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
    redirect: "error",
  });
  if (r.status === 401) {
    forget();
    location.replace("/login");
    throw Error("Session expired");
  }
  if (!r.ok) throw Error((await r.json()).detail || "API request failed");
  if (r.status !== 204) return r.json();
}
