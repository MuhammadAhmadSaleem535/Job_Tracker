const API_URL = import.meta.env.VITE_API_URL;

// Errors keep the same shape the rest of the app already reads:
// err.response.status and err.response.data
class ApiError extends Error {
  constructor(status, data) {
    super(`Request failed with status ${status}`);
    this.response = { status, data };
  }
}

function buildUrl(path, params = {}) {
  const url = new URL(API_URL + path);
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      url.searchParams.set(key, value);
    }
  });
  return url.toString();
}

async function parseBody(res) {
  if (res.status === 204) return null;
  const text = await res.text();
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

async function send(method, path, { params, body } = {}) {
  const headers = {};
  const token = localStorage.getItem("access");
  if (token) headers.Authorization = `Bearer ${token}`;

  let payload;
  if (body instanceof FormData) {
    payload = body; // the browser sets the multipart boundary itself
  } else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  try {
    return await fetch(buildUrl(path, params), { method, headers, body: payload });
  } catch {
    throw new ApiError(0, null); // network error: server unreachable
  }
}

async function refreshAccessToken() {
  const refresh = localStorage.getItem("refresh");
  if (!refresh) return false;
  try {
    const res = await fetch(`${API_URL}/auth/token/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    });
    if (!res.ok) return false;
    const data = await res.json();
    localStorage.setItem("access", data.access);
    return true;
  } catch {
    return false;
  }
}

async function request(method, path, options) {
  let res = await send(method, path, options);

  // Expired access token: refresh it once and retry (not for login/register calls)
  if (res.status === 401 && !path.startsWith("/auth/") && localStorage.getItem("refresh")) {
    if (await refreshAccessToken()) {
      res = await send(method, path, options);
    } else {
      ["access", "refresh", "role", "username"].forEach((k) => localStorage.removeItem(k));
      window.location.href = "/login";
    }
  }

  const data = await parseBody(res);
  if (!res.ok) throw new ApiError(res.status, data);
  return { data };
}

const api = {
  get: (path, options = {}) => request("GET", path, { params: options.params }),
  post: (path, body) => request("POST", path, { body }),
  put: (path, body) => request("PUT", path, { body }),
  patch: (path, body) => request("PATCH", path, { body }),
  delete: (path) => request("DELETE", path),
};

export default api;