import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import Navbar from "../components/Navbar";
import { getEmployerStats } from "../api/stats";
import { STATUSES, statusInfo } from "../utils/constants";

export default function EmployerDashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    getEmployerStats()
      .then(setStats)
      .catch(() => setError(true));
  }, []);

  if (error || !stats) {
    return (
      <div className="board-page">
        <Navbar />
        <div className="jobs-page">
          {error ? (
            <p className="error">Could not load the dashboard. Is the backend running?</p>
          ) : (
            <p className="muted">Loading...</p>
          )}
        </div>
      </div>
    );
  }

  const pieData = STATUSES.map((s) => ({
    name: s.label,
    value: stats.by_status[s.key],
    color: s.color,
  })).filter((d) => d.value > 0);

  const barData = stats.per_job.map((j) => ({
    ...j,
    label: j.title.length > 18 ? `${j.title.slice(0, 17)}…` : j.title,
  }));

  const hasApplicants = stats.total_applicants > 0;

  return (
    <div className="board-page">
      <Navbar />
      <div className="jobs-page">
        <div className="page-head">
          <h2>Dashboard</h2>
          <Link to="/employer/jobs" className="btn-primary link-btn">Manage jobs</Link>
        </div>

        <div className="dash-stack">
          <div className="stats-grid stats-4">
            <div className="stat-card">
              <div className="stat-number">{stats.open_jobs}</div>
              <div className="muted">Open jobs</div>
            </div>
            <div className="stat-card">
              <div className="stat-number">{stats.total_jobs}</div>
              <div className="muted">Total jobs posted</div>
            </div>
            <div className="stat-card">
              <div className="stat-number">{stats.total_applicants}</div>
              <div className="muted">Total applicants</div>
            </div>
            <div className="stat-card" style={{ borderTopColor: statusInfo("offer").color }}>
              <div className="stat-number">{stats.by_status.offer}</div>
              <div className="muted">Offers made</div>
            </div>
          </div>

          {!hasApplicants && (
            <div className="panel">
              <p className="muted">
                No applicants yet. Charts will appear once candidates start applying to your jobs.
              </p>
            </div>
          )}

          {hasApplicants && (
            <div className="charts-grid">
              <div className="panel chart-card">
                <h3>Applicants by status</h3>
                <ResponsiveContainer width="100%" height={260}>
                  <PieChart>
                    <Pie data={pieData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={90} paddingAngle={2}>
                      {pieData.map((d) => (
                        <Cell key={d.name} fill={d.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              <div className="panel chart-card">
                <h3>Applicants per job</h3>
                <ResponsiveContainer width="100%" height={260}>
                  <BarChart data={barData} layout="vertical" margin={{ left: 10, right: 16 }}>
                    <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                    <XAxis type="number" allowDecimals={false} />
                    <YAxis type="category" dataKey="label" width={120} />
                    <Tooltip />
                    <Bar dataKey="applicants" fill="#2563eb" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="panel chart-card chart-wide">
                <h3>Applications, last 14 days</h3>
                <ResponsiveContainer width="100%" height={260}>
                  <LineChart data={stats.over_time} margin={{ left: -10, right: 16 }}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" tickFormatter={(d) => d.slice(5)} />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Line type="monotone" dataKey="applications" stroke="#2563eb" strokeWidth={2} dot={{ r: 3 }} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {stats.recent.length > 0 && (
            <div className="panel">
              <h3>Recent applicants</h3>
              {stats.recent.map((r) => {
                const st = statusInfo(r.status);
                return (
                  <div key={r.id} className="job-row">
                    <div className="job-row-main">
                      <Link to={`/employer/jobs/${r.job_id}/applicants`} className="job-row-title">
                        {r.candidate_name}
                      </Link>
                      <div className="muted">
                        {r.job_title} · {new Date(r.created_at).toLocaleString()}
                      </div>
                    </div>
                    <span className="badge" style={{ background: `${st.color}22`, color: st.color }}>
                      {st.label}
                    </span>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}