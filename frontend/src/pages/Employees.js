import { useState, useEffect } from "react";
import API from "../api";
import "../styles/Employees.css";

function Employees() {
  const [employees, setEmployees] = useState([]);
  const [form, setForm] = useState({
    email: "",
    password: ""
  });
  const [showForm, setShowForm] = useState(false);

  
  const fetchEmployees = async () => {
    try {
      const res = await API.get("/my-employees");
      setEmployees(res.data);
    } catch (err) {
      console.log(err);
      alert("Failed to fetch employees ❌");
    }
  };

  useEffect(() => {
    fetchEmployees();
  }, []);

  
  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    });
  };

  
  const createEmployee = async () => {
    if (!form.email || !form.password) {
      alert("Please fill all fields");
      return;
    }

    try {
      await API.post("/create-employee", form);
      alert("Employee created successfully ✅");

      setForm({ email: "", password: "" });
      setShowForm(false);
      fetchEmployees();
    } catch (err) {
      console.log(err);
      alert("Create failed ❌");
    }
  };

  
  const deleteEmployee = async (id) => {
    if (!window.confirm("Delete this employee?")) return;

    try {
      await API.delete(`/delete-employee/${id}`);
      fetchEmployees();
    } catch (err) {
      console.log(err);
      alert("Delete failed ❌");
    }
  };

  return (
    <div className="employee-container">

      <div className="employee-header">
        <h2>Employee Management</h2>

        <button
          className="create-btn"
          onClick={() => setShowForm(!showForm)}
        >
          + Create Employee
        </button>
      </div>

      
      {showForm && (
        <div className="employee-form">
          <input
            type="email"
            name="email"
            placeholder="Employee Email"
            value={form.email}
            onChange={handleChange}
          />

          <input
            type="password"
            name="password"
            placeholder="Password"
            value={form.password}
            onChange={handleChange}
          />

          <button onClick={createEmployee}>
            Save Employee
          </button>
        </div>
      )}

      
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Email</th>
            <th>Role</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          {employees.map((emp) => (
            <tr key={emp.id}>
              <td>{emp.id}</td>
              <td>{emp.email}</td>
              <td>{emp.role}</td>
              <td>
                <button
                  className="delete-btn"
                  onClick={() => deleteEmployee(emp.id)}
                >
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

    </div>
  );
}

export default Employees;