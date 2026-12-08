export const STATUSES = [
  { key: "applied", label: "Applied", color: "#3b82f6" },
  { key: "interview", label: "Interview", color: "#f59e0b" },
  { key: "waitlisted", label: "Waitlisted", color: "#8b5cf6" },
  { key: "offer", label: "Offer", color: "#10b981" },
  { key: "rejected", label: "Rejected", color: "#ef4444" },
];

export const statusInfo = (key) =>
  STATUSES.find((s) => s.key === key) || { key, label: key, color: "#6b7280" };

export const JOB_TYPES = [
  { key: "full_time", label: "Full-time" },
  { key: "part_time", label: "Part-time" },
  { key: "internship", label: "Internship" },
  { key: "contract", label: "Contract" },
];

export const jobTypeLabel = (key) => JOB_TYPES.find((t) => t.key === key)?.label || key;