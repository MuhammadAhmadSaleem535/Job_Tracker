import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import CompanyForm from "../components/CompanyForm";
import JobForm from "../components/JobForm";
import {
  createJob,
  deleteJob,
  getMyCompany,
  getMyJobs,
  saveMyCompany,
  updateJob,
} from "../api/jobs";
import { jobTypeLabel } from "../utils/constants";
import { errorText } from "../utils/errors";

export default function EmployerJobs() {
  const [company, setCompany] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [editingCompany, setEditingCompany] = useState(false);
  const [jobModal, setJobModal] = useState(null); // null | "new" | a job object

  useEffect(() => {
    async function load() {
      try {
        const [c, j] = await Promise.all([
          // 404 just means "no company yet"
          getMyCompany().catch((err) =>
            err.response?.status === 404 ? null : Promise.reject(err)
          ),
          getMyJobs(),
        ]);
        setCompany(c);
        setJobs(j);
      } catch {
        setError("Could not load your data. Is the backend running?");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const handleSaveCompany = async (data) => {
    const saved = await saveMyCompany(data);
    setCompany(saved);
    setEditingCompany(false);
  };

  const handleSaveJob = async (data) => {
    if (jobModal === "new") {
      const created = await createJob(data);
      setJobs((prev) => [created, ...prev]);
    } else {
      const updated = await updateJob(jobModal.id, data);
      setJobs((prev) => prev.map((j) => (j.id === updated.id ? updated : j)));
    }
    setJobModal(null);
  };

  const toggleOpen = async (job) => {
    setError("");
    try {
      const updated = await updateJob(job.id, { is_open: !job.is_open });
      setJobs((prev) => prev.map((j) => (j.id === updated.id ? updated : j)));
    } catch (err) {
      setError(errorText(err));
    }
  };

  const handleDelete = async (job) => {
    if (!window.confirm(`Delete "${job.title}"? This also removes its applications.`)) return;
    setError("");
    try {
      await deleteJob(job.id);
      setJobs((prev) => prev.filter((j) => j.id !== job.id));
    } catch (err) {
      setError(errorText(err));
    }
  };

  return (
    <div className="board-page">
      <Navbar />
      <div className="jobs-page">
        {loading && <p className="muted">Loading...</p>}
        {error && <p className="error">{error}</p>}

        {!loading && (!company || editingCompany) && (
          <CompanyForm
            company={company}
            onSubmit={handleSaveCompany}
            onCancel={company ? () => setEditingCompany(false) : null}
          />
        )}

        {!loading && company && !editingCompany && (
          <>
            <div className="panel company-box">
              <div>
                <h3>{company.name}</h3>
                <p className="muted">
                  {[company.location, company.website].filter(Boolean).join(" · ") || "No details yet"}
                </p>
                {company.description && <p>{company.description}</p>}
              </div>
              <button className="btn-secondary" onClick={() => setEditingCompany(true)}>
                Edit company
              </button>
            </div>

            <div className="page-head">
              <h2>My jobs</h2>
              <button className="btn-primary" onClick={() => setJobModal("new")}>+ Post a job</button>
            </div>

            <div className="panel">
              {jobs.length === 0 && (
                <p className="muted">You haven't posted any jobs yet. Click "+ Post a job" to start.</p>
              )}
              {jobs.map((job) => (
                <div key={job.id} className="job-row">
                  <div className="job-row-main">
                    <Link to={`/jobs/${job.id}`} className="job-row-title">{job.title}</Link>
                    <div className="job-tags">
                      <span className={`tag ${job.is_open ? "tag-open" : "tag-closed"}`}>
                        {job.is_open ? "Open" : "Closed"}
                      </span>
                      <span className="tag">{jobTypeLabel(job.job_type)}</span>
                      {job.location && <span className="tag">{job.location}</span>}
                      {job.deadline && <span className="tag">Due {job.deadline}</span>}
                    </div>
                  </div>
                  <div className="job-row-actions">
                    <Link to={`/employer/jobs/${job.id}/applicants`} className="btn-primary btn-small link-btn">Applicants</Link>
                    <button className="btn-secondary btn-small" onClick={() => setJobModal(job)}>Edit</button>
                    <button className="btn-secondary btn-small" onClick={() => toggleOpen(job)}>
                      {job.is_open ? "Close" : "Reopen"}
                    </button>
                    <button className="btn-danger btn-small" onClick={() => handleDelete(job)}>Delete</button>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </div>

      {jobModal && (
        <JobForm
          job={jobModal === "new" ? null : jobModal}
          onSubmit={handleSaveJob}
          onCancel={() => setJobModal(null)}
        />
      )}
    </div>
  );
}