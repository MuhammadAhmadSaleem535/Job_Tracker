import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import Navbar from "../components/Navbar";
import ApplyModal from "../components/ApplyModal";
import MatchChecker from "../components/MatchChecker";
import { useAuth } from "../context/AuthContext";
import { getJob } from "../api/jobs";
import { getApplications } from "../api/applications";
import { jobTypeLabel, statusInfo } from "../utils/constants";

export default function JobDetail() {
  const { id } = useParams();
  const { isAuthed, role } = useAuth();
  const [job, setJob] = useState(null);
  const [error, setError] = useState(false);
  const [application, setApplication] = useState(null);
  const [showApply, setShowApply] = useState(false);

  useEffect(() => {
    getJob(id).then(setJob).catch(() => setError(true));
  }, [id]);

  // Has this candidate already applied?
  useEffect(() => {
    if (role !== "candidate") return;
    getApplications()
      .then((list) => setApplication(list.find((a) => String(a.job) === String(id)) || null))
      .catch(() => {});
  }, [id, role]);

  const today = new Date().toLocaleDateString("en-CA");
  const deadlinePassed = job?.deadline && job.deadline < today;
  const canApply = job?.is_open && !deadlinePassed;

  return (
    <div className="board-page">
      <Navbar />
      <div className="jobs-page">
        <Link to="/" className="back-link">← Back to jobs</Link>

        {error && <p className="error">Job not found.</p>}
        {!job && !error && <p className="muted">Loading...</p>}

        {job && (
          <div className="panel job-detail">
            <h2>{job.title}</h2>
            <div className="job-company">{job.company_name}</div>
            <div className="job-tags">
              <span className="tag">{jobTypeLabel(job.job_type)}</span>
              {job.location && <span className="tag">{job.location}</span>}
              {job.salary_range && <span className="tag">{job.salary_range}</span>}
              {!job.is_open && <span className="tag tag-closed">Closed</span>}
            </div>
            {job.deadline && <p className="card-deadline">Apply by {job.deadline}</p>}

            <h4>About the role</h4>
            <p className="job-description">{job.description}</p>

            <div className="apply-box">
              {!isAuthed && (
                <p>
                  <Link to="/login">Log in</Link> or <Link to="/register">register</Link> as a
                  candidate to apply.
                </p>
              )}

              {isAuthed && role === "employer" && (
                <p className="muted">You're logged in as an employer.</p>
              )}

              {isAuthed && role === "candidate" && application && (
                <p>
                  You applied to this job. Status:{" "}
                  <span
                    className="badge"
                    style={{
                      background: `${statusInfo(application.status).color}22`,
                      color: statusInfo(application.status).color,
                    }}
                  >
                    {statusInfo(application.status).label}
                  </span>{" "}
                  <Link to="/applications">View all my applications</Link>
                </p>
              )}

              {isAuthed && role === "candidate" && !application && canApply && (
                <button className="btn-primary" onClick={() => setShowApply(true)}>
                  Apply now
                </button>
              )}

              {isAuthed && role === "candidate" && !application && !canApply && (
                <p className="muted">Applications are closed for this job.</p>
              )}
            </div>

            {isAuthed && role === "candidate" && <MatchChecker job={job} />}
          </div>
        )}
      </div>

      {showApply && job && (
        <ApplyModal
          job={job}
          onClose={() => setShowApply(false)}
          onApplied={(app) => {
            setApplication(app);
            setShowApply(false);
          }}
        />
      )}
    </div>
  );
}