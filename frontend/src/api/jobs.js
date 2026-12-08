import api from "./client";

export const getJobs = (params = {}) => {
  const clean = Object.fromEntries(Object.entries(params).filter(([, v]) => v));
  return api.get("/jobs/", { params: clean }).then((r) => r.data);
};

export const getJob = (id) => api.get(`/jobs/${id}/`).then((r) => r.data);

// employer
export const getMyJobs = () => api.get("/jobs/mine/").then((r) => r.data);
export const createJob = (data) => api.post("/jobs/", data).then((r) => r.data);
export const updateJob = (id, data) => api.patch(`/jobs/${id}/`, data).then((r) => r.data);
export const deleteJob = (id) => api.delete(`/jobs/${id}/`);

export const getMyCompany = () => api.get("/company/me/").then((r) => r.data);
export const saveMyCompany = (data) => api.put("/company/me/", data).then((r) => r.data);
