import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import Navbar from "../components/Navbar";
import { getApplications, withdrawApplication } from "../api/applications";
import { STATUSES, statusInfo } from "../utils/constants";
import { errorText } from "../utils/errors";

// Monday of the week containing this date
function weekStart(date) {
  const d = new Date(date);
  d.setHours(0, 0, 0, 0);
  d.setDate(d.getDate() - ((d.getDay() + 6) % 7));
  return d;
}

// Applications per week for the last 8 weeks (zeros included)
function weeklyCounts(apps) {
  const thisWeek = weekStart(new Date());
  const buckets = [];
  for (let i = 7; i >= 0; i--) {
    const start = new Date(thisWeek);
    start.setDate(start.getDate() - 7 * i);
    buckets.push({
      key: start.toLocaleDateString("en-CA"),
      label: start.toLocaleDateString(undefined, { month: "short", day: "numeric" }),
      applications: 0,
    });
  }
  apps.forEach((a) => {
    const key = weekStart(a.created_at).toLocaleDateString("en-CA");
    const bucket = buckets.find((b) => b.key === key);
    if (bucket) bucket.applications += 1;
  });
  return buckets;
}

export default function MyApplications() {
  const [apps, setApps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("");

  useEffect(() => {
    getApplications()
      .then(setApps)
      .catch(() => setError("Could not load your applications. Is the backend running?"))
      .finally(() => setLoading(false));
  }, []);

  const handleWithdraw = async (app) => {
    if (!window.confirm(`Withdraw your application to ${app.job_title} at ${app.company_name}?`)) return;
    setError("");
    try {
      await withdrawApplication(app.id);
      setApps((prev) => prev.filter((a) => a.id !== app.id));
    } catch (err) {
      setError(errorText(err));
    }
  };

  const counts = Object.fromEntries(STATUSES.map((s) => [s.key, 0]));
  apps.forEach((a) => {
    if (counts[a.status] !== undefined) counts[a.status] += 1;
  });

  const pieData = STATUSES.map((s) => ({
    name: s.label,
    value: counts[s.key],
    color: s.color,
  })).filter((d) => d.value > 0);

  const weekly = weeklyCounts(apps);
  const shown = filter ? apps.filter((a) => a.status === filter) : apps;

  return (
    <div className="board-page">
      <Navbar />
      <div className="jobs-page">
        <div className="page-head">
          <h2>My applications</h2>
          <Link to="/" className="btn-primary link-btn">Browse jobs</Link>
        </div>

        {error && <p className="error">{error}</p>}
        {loading && <p className="muted">Loading...</p>}

        {!loading && (
          <>
            <div className="status-summary">
              <button
                className={`summary-chip ${filter === "" ? "active" : ""}`}
                onClick={() => setFilter("")}
              >
                <strong>{apps.length}</strong> All
              </button>
              {STATUSES.map((s) => (
                <button
                  key={s.key}
                  className={`summary-chip ${filter === s.key ? "active" : ""}`}
                  style={{ borderColor: s.color }}
                  onClick={() => setFilter(filter === s.key ? "" : s.key)}
                >
                  <strong>{counts[s.key]}</strong> {s.label}
                </button>
              ))}
            </div>

            {apps.length > 0 && (
              <div className="charts-grid chart-gap">
                <div className="panel chart-card">
                  <h3>Where you stand</h3>
                  <ResponsiveContainer width="100%" height={240}>
                    <PieChart>
                      <Pie
                        data={pieData}
                        dataKey="value"
                        nameKey="name"
                        innerRadius={50}
                        outerRadius={85}
                        paddingAngle={2}
                      >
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
                  <h3>Applications per week</h3>
                  <ResponsiveContainer width="100%" height={240}>
                    <BarChart data={weekly} margin={{ left: -15, right: 8 }}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="label" />
                      <YAxis allowDecimals={false} />
                      <Tooltip />
                      <Bar dataKey="applications" fill="#2563eb" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}

            <div className="panel">
              {apps.length === 0 && (
                <p className="muted">
                  You haven't applied to anything yet. <Link to="/">Browse jobs</Link> to get started.
                </p>
              )}
              {apps.length > 0 && shown.length === 0 && (
                <p className="muted">No applications with that status.</p>
              )}
              {shown.map((app) => {
                const st = statusInfo(app.status);
                return (
                  <div key={app.id} className="job-row">
                    <div className="job-row-main">
                      <Link to={`/jobs/${app.job}`} className="job-row-title">{app.job_title}</Link>
                      <div className="muted">
                        {app.company_name} · Applied {new Date(app.created_at).toLocaleDateString()}
                      </div>
                      <a href={app.resume} target="_blank" rel="noreferrer" className="resume-link">
                        View my resume
                      </a>
                    </div>
                    <div className="job-row-actions">
                      <span className="badge" style={{ background: `${st.color}22`, color: st.color }}>
                        {st.label}
                      </span>
                      <button className="btn-danger btn-small" onClick={() => handleWithdraw(app)}>
                        Withdraw
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          </>
        )}
      </div>
    </div>
  );
}