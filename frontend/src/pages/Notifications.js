import { useEffect, useState } from "react";
import API from "../api";
import "../styles/Notifications.css";

function Notifications() {
  const [notifications, setNotifications] = useState([]);

  useEffect(() => {
    fetchNotifications();
  }, []);

  const fetchNotifications = async () => {
    try {
      const res = await API.get("/users/notifications");
      setNotifications(res.data);
    } catch (err) {
      console.log(err);
    }
  };

  const markAsRead = async (id) => {
    await API.put(`/users/notifications/read/${id}`);
    fetchNotifications();
  };

  const deleteNotification = async (id) => {
    await API.delete(`/users/notifications/delete/${id}`);
    fetchNotifications();
  };

  return (
    <div className="notifications-container">
      <h2>Notifications</h2>

      {notifications.length === 0 ? (
        <p>No notifications</p>
      ) : (
        notifications.map((note) => (
          <div
            key={note.id}
            className={`notification-card ${
              note.is_read === 0 ? "unread" : ""
            }`}
          >
            <div className="notification-text">
              <p>{note.message}</p>
              <small>{new Date(note.created_at).toLocaleString()}</small>
            </div>

            <div className="notification-actions">
              {note.is_read === 0 && (
                <button onClick={() => markAsRead(note.id)}>
                  Mark Read
                </button>
              )}

              <button
                className="delete-btn"
                onClick={() => deleteNotification(note.id)}
              >
                Delete
              </button>
            </div>
          </div>
        ))
      )}
    </div>
  );
}

export default Notifications;