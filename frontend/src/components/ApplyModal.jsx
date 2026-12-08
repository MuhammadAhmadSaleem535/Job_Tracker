import { useState } from "react";
import { applyToJob } from "../api/applications";
import { errorText } from "../utils/errors";

const MAX_MB = 5;
const ALLOWED = [".pdf", ".doc", ".docx"];

export default function ApplyModal({ job, onClose, onApplied }) {
  const [coverLetter, setCoverLetter] = useState("");
  const [resume, setResume] = useState(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const handleFile = (e) => {
    const file = e.target.files[0];
    setError("");
    if (!file) {
      setResume(null);
      return;
    }
    const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    if (!ALLOWED.includes(ext)) {
      setError("Resume must be a PDF, DOC or DOCX file.");
      e.target.value = "";
      setResume(null);
      return;
    }
    if (file.size > MAX_MB * 1024 * 1024) {
      setError(`Resume must be under ${MAX_MB} MB.`);
      e.target.value = "";
      setResume(null);
      return;
    }
    setResume(file);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (!resume) {
      setError("Please attach your resume.");
      return;
    }
    setSaving(true);
    try {
      const app = await applyToJob(job.id, coverLetter.trim(), resume);
      onApplied(app);
    } catch (err) {
      setError(errorText(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <form className="modal modal-wide" onClick={(e) => e.stopPropagation()} onSubmit={handleSubmit}>
        <h3>Apply to {job.title}</h3>
        <p className="muted">{job.company_name}</p>
        {error && <p className="error">{error}</p>}

        <label className="field-label">
          Cover letter (optional)
          <textarea
            value={coverLetter}
            onChange={(e) => setCoverLetter(e.target.value)}
            placeholder="Tell them why you're a good fit..."
          />
        </label>

        <label className="field-label">
          Resume * (PDF, DOC or DOCX, max {MAX_MB} MB)
          <input type="file" accept=".pdf,.doc,.docx" onChange={handleFile} />
        </label>

        <div className="modal-actions">
          <button type="button" className="btn-secondary" onClick={onClose}>Cancel</button>
          <button type="submit" className="btn-primary" disabled={saving}>
            {saving ? "Submitting..." : "Submit application"}
          </button>
        </div>
      </form>
    </div>
  );
}