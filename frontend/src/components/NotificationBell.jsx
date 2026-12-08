import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { getNotifications, markAllRead, markRead } from "../api/notifications";

export default function NotificationBell() {
  const { role } = useAuth();
  const navigate = useNavigate();
  const [data, setData] = useState({ unread: 0, results: [] });
  const [open, setOpen] = useState(false);

  // Check for new notifications every 15 seconds
  useEffect(() => {
    let active = true;
    const load = () =>
      getNotifications()
        .then((d) => {
          if (active) setData(d);
        })
        .catch(() => {});
    load();
    const timer = setInterval(load, 15000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  const handleClick = async (n) => {
    setOpen(false);
    if (!n.is_read) {
      setData((prev) => ({
        unread: Math.max(0, prev.unread - 1),
        results: prev.results.map((x) => (x.id === n.id ? { ...x, is_read: true } : x)),
      }));
      markRead(n.id).catch(() => {});
    }
    if (role === "employer") {
      navigate(n.job ? `/employer/jobs/${n.job}/applicants` : "/employer/jobs");
    } else {
      navigate("/applications");
    }
  };

  const handleReadAll = async () => {
    setData((prev) => ({
      unread: 0,
      results: prev.results.map((x) => ({ ...x, is_read: true })),
    }));
    markAllRead().catch(() => {});
  };

  return (
    <div className="bell-wrap">
      <button className="bell-btn" onClick={() => setOpen(!open)} aria-label="Notifications">
        🔔
        {data.unread > 0 && <span className="bell-badge">{data.unread > 9 ? "9+" : data.unread}</span>}
      </button>

      {open && (
        <>
          <div className="notif-backdrop" onClick={() => setOpen(false)} />
          <div className="notif-panel">
            <div className="notif-head">
              <strong>Notifications</strong>
              {data.unread > 0 && (
                <button className="link-like" onClick={handleReadAll}>Mark all read</button>
              )}
            </div>
            {data.results.length === 0 && <p className="muted notif-empty">Nothing yet.</p>}
            {data.results.map((n) => (
              <button
                key={n.id}
                className={`notif-item ${n.is_read ? "" : "unread"}`}
                onClick={() => handleClick(n)}
              >
                <span>{n.message}</span>
                <small className="muted">{new Date(n.created_at).toLocaleString()}</small>
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  );
}