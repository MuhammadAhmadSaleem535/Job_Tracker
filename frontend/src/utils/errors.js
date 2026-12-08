export function errorText(err) {
  const data = err.response?.data;
  if (!data) return "Could not reach the server. Is the backend running?";
  if (typeof data === "string") return "Something went wrong. Please try again.";
  if (data.detail) return data.detail;
  const [field, value] = Object.entries(data)[0];
  const msg = Array.isArray(value) ? value[0] : value;
  return `${field}: ${msg}`;
}