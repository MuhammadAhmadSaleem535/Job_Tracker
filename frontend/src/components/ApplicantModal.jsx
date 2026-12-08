import { useState } from "react";
import NotesList from "./NotesList";
import { STATUSES } from "../utils/constants";
import { errorText } from "../utils/errors";

export default function ApplicantModal({ app, onClose, onStatusChange, onAddNote }) {
  const [error, setError] = useState("");

  const handleStatus = async (e) => {
    setError("");
    const ok = await onStatusChange(app, e.target.value);
    if (!ok) setError("Could not update the status. Try again.");
  };

  const addNote = async (text) => {
    setError("");
    try {
      await onAddNote(app, text);
    } catch (err) {
      setError(errorText(err));
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal modal-wide" onClick={(e) => e.stopPropagation()}>
        <div className="modal-top">
          <h3>{app.candidate_name}</h3>
          <button type="button" className="btn-secondary" onClick={onClose}>Close</button>
        </div>

        {error && <p className="error">{error}</p>}

        <div className="applicant-info">
          <div><span className="muted">Applying for:</span> {app.job_title}</div>
          <div>
            <span className="muted">Email:</span>{" "}
            {app.candidate_email ? (
              <a href={`mailto:${app.candidate_email}`}>{app.candidate_email}</a>
            ) : (
              "not provided"
            )}
          </div>
          <div><span className="muted">Applied:</span> {new Date(app.created_at).toLocaleString()}</div>
          <div>
            <a href={app.resume} target="_blank" rel="noreferrer" className="resume-link">
              Open resume
            </a>
          </div>
        </div>

        <label className="field-label">
          Status
          <select value={app.status} onChange={handleStatus}>
            {STATUSES.map((s) => (
              <option key={s.key} value={s.key}>{s.label}</option>
            ))}
          </select>
        </label>

        <div className="section">
          <h4>Cover letter</h4>
          {app.cover_letter ? (
            <p className="cover-letter">{app.cover_letter}</p>
          ) : (
            <p className="muted">No cover letter.</p>
          )}
        </div>

        <NotesList notes={app.notes || []} onAdd={addNote} />
      </div>
    </div>
  );
}