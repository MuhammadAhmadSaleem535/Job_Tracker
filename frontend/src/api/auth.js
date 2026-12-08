import api from "./client";

export async function login(username, password) {
  const { data } = await api.post("/auth/token/", { username, password });
  localStorage.setItem("access", data.access);
  localStorage.setItem("refresh", data.refresh);
  localStorage.setItem("role", data.role);
  localStorage.setItem("username", data.username);
  return data;
}

export async function register(username, email, password, role) {
  await api.post("/auth/register/", { username, email, password, role });
}

export function logout() {
  ["access", "refresh", "role", "username"].forEach((k) => localStorage.removeItem(k));
}
