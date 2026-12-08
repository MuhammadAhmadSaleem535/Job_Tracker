import api from "./client";

export const getEmployerStats = () => api.get("/stats/employer/").then((r) => r.data);