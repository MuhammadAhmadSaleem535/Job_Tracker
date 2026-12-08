import { useState } from "react";
import { JOB_TYPES } from "../utils/constants";
import { errorText } from "../utils/errors";

export default function JobForm({ job, onSubmit, onCancel }) {
  const [form, setForm] = useState({
    title: job?.title || "",
    description: job?.description || "",
    location: job?.location || "",
    job_type: job?.job_type || "full_time",
    salary_range: job?.salary_range || "",
    deadline: job?.deadline || "",
  });
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    const today = new Date().toLocaleDateString("en-CA");
    if (form.title.trim().length < 3) {
      setError("Title must be at least 3 characters.");
      return;
    }
    if (form.description.trim().length < 20) {
      setError("Description must be at least 20 characters.");
      return;
    }
    if (form.deadline && form.deadline < today && form.deadline !== job?.deadline) {
      setError("Deadline can't be in the past.");
      return;
    }

    setSaving(true);
    try {
      await onSubmit({ ...form, deadline: form.deadline || null });
    } catch (err) {
      setError(errorText(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onCancel}>
      <form className="modal modal-wide" onClick={(e) => e.stopPropagation()} onSubmit={handleSubmit}>
        <h3>{job ? "Edit job" : "Post a job"}</h3>
        {error && <p className="error">{error}</p>}
        <input name="title" placeholder="Job title *" value={form.title} onChange={handleChange} required />
        <textarea name="description" placeholder="Description * (what the role involves, requirements...)" value={form.description} onChange={handleChange} required />
        <input name="location" placeholder="Location" value={form.location} onChange={handleChange} />
        <div className="two-col">
          <label className="field-label">
            Job type
            <select name="job_type" value={form.job_type} onChange={handleChange}>
              {JOB_TYPES.map((t) => (
                <option key={t.key} value={t.key}>{t.label}</option>
              ))}
            </select>
          </label>
          <label className="field-label">
            Application deadline
            <input name="deadline" type="date" value={form.deadline} onChange={handleChange} />
          </label>
        </div>
        <input name="salary_range" placeholder="Salary range (e.g. 80k-120k PKR)" value={form.salary_range} onChange={handleChange} />
        <div className="modal-actions">
          <button type="button" className="btn-secondary" onClick={onCancel}>Cancel</button>
          <button type="submit" className="btn-primary" disabled={saving}>
            {saving ? "Saving..." : job ? "Save changes" : "Post job"}
          </button>
        </div>
      </form>
    </div>
  );
}