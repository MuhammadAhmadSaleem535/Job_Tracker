import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import NotificationBell from "./NotificationBell";

export default function Navbar() {
  const { isAuthed, role, username, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <header className="navbar">
      <div className="nav-left">
        <Link to="/" className="brand">
          <h1>Job Portal</h1>
        </Link>
        <nav className="nav-links">
          <NavLink to="/" end>Jobs</NavLink>
          {role === "employer" && <NavLink to="/employer/dashboard">Dashboard</NavLink>}
          {role === "employer" && <NavLink to="/employer/jobs" end>My jobs</NavLink>}
          {role === "candidate" && <NavLink to="/applications">My applications</NavLink>}
        </nav>
      </div>
      <div className="nav-actions">
        {isAuthed ? (
          <>
            <NotificationBell />
            {username && <span className="muted nav-user">{username} · {role}</span>}
            <button className="btn-secondary" onClick={handleLogout}>Log out</button>
          </>
        ) : (
          <>
            <Link to="/login" className="btn-secondary link-btn">Log in</Link>
            <Link to="/register" className="btn-primary link-btn">Register</Link>
          </>
        )}
      </div>
    </header>
  );
}