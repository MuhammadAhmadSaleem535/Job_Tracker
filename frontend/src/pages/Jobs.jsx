import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import { getJobs } from "../api/jobs";
import { JOB_TYPES, jobTypeLabel } from "../utils/constants";

export default function Jobs() {
  const [filters, setFilters] = useState({ search: "", location: "", job_type: "" });
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  const handleChange = (e) => setFilters({ ...filters, [e.target.name]: e.target.value });

  // Wait 300ms after typing stops, then fetch
  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(true);
      setError(false);
      getJobs(filters)
        .then(setJobs)
        .catch(() => setError(true))
        .finally(() => setLoading(false));
    }, 300);
    return () => clearTimeout(timer);
  }, [filters]);

  return (
    <div className="board-page">
      <Navbar />

      <div className="jobs-page">
        <div className="filters">
          <input
            name="search"
            type="search"
            placeholder="Search title, company, keywords..."
            value={filters.search}
            onChange={handleChange}
          />
          <input
            name="location"
            placeholder="Location"
            value={filters.location}
            onChange={handleChange}
          />
          <select name="job_type" value={filters.job_type} onChange={handleChange}>
            <option value="">All types</option>
            {JOB_TYPES.map((t) => (
              <option key={t.key} value={t.key}>{t.label}</option>
            ))}
          </select>
        </div>

        {error && <p className="error">Could not load jobs. Is the backend running?</p>}
        {loading && !error && <p className="muted">Loading...</p>}
        {!loading && !error && jobs.length === 0 && (
          <p className="muted">No jobs match your search.</p>
        )}

        <div className="job-grid">
          {jobs.map((job) => (
            <Link to={`/jobs/${job.id}`} key={job.id} className="job-card">
              <div className="job-title">{job.title}</div>
              <div className="job-company">{job.company_name}</div>
              <div className="job-tags">
                <span className="tag">{jobTypeLabel(job.job_type)}</span>
                {job.location && <span className="tag">{job.location}</span>}
                {job.salary_range && <span className="tag">{job.salary_range}</span>}
              </div>
              <div className="muted">Posted {new Date(job.created_at).toLocaleDateString()}</div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}