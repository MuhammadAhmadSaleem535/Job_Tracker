import api from "./client";

export const getApplications = (params = {}) =>
  api.get("/applications/", { params }).then((r) => r.data);

export const applyToJob = (jobId, coverLetter, resume) => {
  const fd = new FormData();
  fd.append("job", jobId);
  fd.append("cover_letter", coverLetter);
  fd.append("resume", resume);
  return api.post("/applications/", fd).then((r) => r.data);
};

export const withdrawApplication = (id) => api.delete(`/applications/${id}/`);

// employer
export const moveApplication = (id, status, position) =>
  api.post(`/applications/${id}/move/`, { status, position }).then((r) => r.data);

export const addApplicantNote = (id, text) =>
  api.post(`/applications/${id}/notes/`, { text }).then((r) => r.data);
