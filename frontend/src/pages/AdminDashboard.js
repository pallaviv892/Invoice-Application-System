import { useEffect, useState } from "react";
import API from "../api";
import "../styles/AdminDashboard.css";

function AdminDashboard() {
  const [activeTab, setActiveTab] = useState("users");

  const [users, setUsers] = useState([]);
  const [companies, setCompanies] = useState([]);

  useEffect(() => {
    if (activeTab === "users") fetchUsers();
    if (activeTab === "companies") fetchCompanies();
  }, [activeTab]);

  const fetchUsers = async () => {
    const res = await API.get("/admin/users");
    setUsers(res.data);
  };

  const fetchCompanies = async () => {
    const res = await API.get("/admin/companies");
    setCompanies(res.data);
  };

  const deleteUser = async (id) => {
    if (!window.confirm("Delete this user?")) return;
    await API.delete(`/admin/delete-user/${id}`);
    fetchUsers();
  };

  const deleteCompany = async (id) => {
    if (!window.confirm("Delete this company?")) return;
    await API.delete(`/admin/delete-company/${id}`);
    fetchCompanies();
  };

  return (
    <div className="admin-layout">

      {/* Sidebar */}
      <div className="admin-sidebar">
        <div className="sidebar-header">
          <img src="/admin-small.png" alt="Admin" />
          <h2>Admin Panel</h2>
        </div>

        <button onClick={() => setActiveTab("users")}>Users</button>
        <button onClick={() => setActiveTab("companies")}>Companies</button>
      </div>

      
      <div className="admin-content">

        {activeTab === "users" && (
          <>
            <h2>All Users</h2>
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Email</th>
                  <th>Role</th>
                  <th>Company ID</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {users.map(u => (
                  <tr key={u.id}>
                    <td>{u.id}</td>
                    <td>{u.email}</td>
                    <td>{u.role}</td>
                    <td>{u.company_id || "—"}</td>
                    <td>
                      <button onClick={() => deleteUser(u.id)}>
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}

        {activeTab === "companies" && (
          <>
            <h2>All Companies</h2>
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {companies.map(c => (
                  <tr key={c.id}>
                    <td>{c.id}</td>
                    <td>{c.name}</td>
                    <td>
                      <button className="delete-btn" onClick={() => deleteCompany(c.id)}>
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}

      </div>
    </div>
  );
}

export default AdminDashboard;