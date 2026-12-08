import { useState } from "react";
import { errorText } from "../utils/errors";

export default function CompanyForm({ company, onSubmit, onCancel }) {
  const [form, setForm] = useState({
    name: company?.name || "",
    description: company?.description || "",
    website: company?.website || "",
    location: company?.location || "",
  });
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (form.name.trim().length < 2) {
      setError("Company name must be at least 2 characters.");
      return;
    }
    setSaving(true);
    try {
      await onSubmit(form);
    } catch (err) {
      setError(errorText(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <form className="panel form-panel" onSubmit={handleSubmit}>
      <h3>{company ? "Edit company profile" : "Set up your company profile"}</h3>
      {!company && <p className="muted">You need a company profile before you can post jobs.</p>}
      {error && <p className="error">{error}</p>}
      <input name="name" placeholder="Company name *" value={form.name} onChange={handleChange} required />
      <textarea name="description" placeholder="About the company" value={form.description} onChange={handleChange} />
      <input name="website" type="url" placeholder="Website (https://...)" value={form.website} onChange={handleChange} />
      <input name="location" placeholder="Location" value={form.location} onChange={handleChange} />
      <div className="modal-actions">
        {onCancel && (
          <button type="button" className="btn-secondary" onClick={onCancel}>Cancel</button>
        )}
        <button type="submit" className="btn-primary" disabled={saving}>
          {saving ? "Saving..." : "Save company"}
        </button>
      </div>
    </form>
  );
}