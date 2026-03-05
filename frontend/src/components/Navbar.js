import { Link, useNavigate } from "react-router-dom";
import { useEffect, useState, useCallback } from "react";
import "../styles/Navbar.css";

function Navbar() {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem("user"));
  const token = localStorage.getItem("token");

  const [unreadCount, setUnreadCount] = useState(0);

  // 🔁 Fetch unread count only
  const fetchUnreadCount = useCallback(async () => {
    try {
      const res = await fetch(
        "http://127.0.0.1:8000/notifications/unread-count",
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await res.json();
      setUnreadCount(data.unread || 0);
    } catch (err) {
      console.error("Unread count error:", err);
    }
  }, [token]);

  useEffect(() => {
    fetchUnreadCount();
    const interval = setInterval(fetchUnreadCount, 10000);
    return () => clearInterval(interval);
  }, [fetchUnreadCount]);

  return (
    <nav className="navbar">
      <div className="nav-items">
        <Link to="/dashboard">Dashboard</Link>
        <Link to="/invoices">Invoices</Link>
        <Link to="/expenses">Expenses</Link>

        {user && user.role === "admin" && (
          <Link to="/admin-dashboard">Admin</Link>
        )}

        {user && user.role === "manager" && (
          <Link to="/customers">Customers</Link>
        )}


        <div
          className="notification-btn"
          onClick={() => navigate("/notifications")}
        >
          <span className="bell-icon">
            🔔
            {unreadCount > 0 && (
              <span className="badge">{unreadCount}</span>
            )}
          </span>
          <span className="bell-text">Notifications</span>
        </div>

        <button
          onClick={() => {
            localStorage.removeItem("token");
            localStorage.removeItem("user");
            window.location.href = "/";
          }}
        >
          Logout
        </button>
      </div>
    </nav>
  );
}

export default Navbar;