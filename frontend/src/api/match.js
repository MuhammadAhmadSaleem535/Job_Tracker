import api from "./client";

export const matchResume = (jobId, resume) => {
  const fd = new FormData();
  fd.append("resume", resume);
  return api.post(`/jobs/${jobId}/match/`, fd).then((r) => r.data);
};