import { useState, useEffect, useCallback } from "react";
import API from "../api";
import "../styles/Expenses.css";
import { useNavigate } from "react-router-dom";

function Expenses() {

  const emptyForm = {
    category: "",
    description: "",
    amount: "",
    expense_date: "",
  };
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [expenses, setExpenses] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [search, setSearch] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);
  const navigate = useNavigate();
  // fetch expenses
  const fetchExpenses = useCallback(async () => {
    try {
      const res = await API.get(`expenses/my-expenses?search=${search}`);
      setExpenses(res.data);
    } catch (err) {
      console.log(err);
      alert("Fetch Failed ❌");
    }
  }, [search]);

  useEffect(() => {
    fetchExpenses();
  }, [fetchExpenses]);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };
  

  // create expense
  const createExpense = async () => {
    try {
      await API.post("/expenses/create-expense", {
        ...form,
        amount: Number(form.amount),
      });

      setForm(emptyForm);
      setShowForm(false);
      fetchExpenses();
    } catch (err) {
      console.log(err);
      alert("Create Failed ❌");
    }
  };
  const viewExpense = (id) => {
  navigate(`/expense-view/${id}`);
};

  // delete expense
  const deleteExpense = async (id) => {
    if (!window.confirm("Delete this expense?")) return;

    try {
      await API.delete(`/expenses/delete-expense/${id}`);
      fetchExpenses();
    } catch (err) {
      console.log(err);
      alert("Delete Failed ❌");
    }
  };

  // export expenses
  const exportExpenses = async () => {
    try {
      const res = await API.get("/expenses/export-expenses", {
        responseType: "blob",
      });

      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", "expenses.pdf");
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      console.log(err);
      alert("Export Failed ❌");
    }
  };
const editExpense = (expense) => {
  setEditingId(expense.id);

  setForm({
    category: expense.category,
    description: expense.description,
    amount: expense.amount,
    expense_date: expense.expense_date,
  });

  setShowForm(true);
};
const updateExpense = async () => {
  try {
    await API.put(`/expenses/update-expense/${editingId}`, {
      ...form,
      amount: Number(form.amount),
    });

    alert("Expense Updated ✅");

    setEditingId(null);
    setForm(emptyForm);
    setShowForm(false);
    fetchExpenses();

  } catch (err) {
    console.log(err);
    alert("Update Failed ❌");
  }
};
  const handleFileChange = (e) => {
    setSelectedFile(e.target.files[0]);
  };

  const importExpenses = async () => {
    if (!selectedFile) {
      alert("Please select Excel file");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      await API.post("/expenses/import-expenses", formData);
      alert("Import Success ✅");
      setSelectedFile(null);
      fetchExpenses();
    } catch (err) {
      console.log(err);
      alert("Import Failed ❌");
    }
  };
  // download single expense
const downloadExpense = async (id) => {
  try {
    const res = await API.get(`/expenses/download-expense/${id}`, {
      responseType: "blob",
    });

    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `expense_${id}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();

  } catch (err) {
    console.log(err);
    alert("Download Failed ❌");
  }
};
const downloadExpensesZip = async () => {
  try {
    const res = await API.get("/expenses/download-expenses/zip", {
      responseType: "blob",
    });

    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement("a");

    link.href = url;
    link.setAttribute("download", "expenses.zip");

    document.body.appendChild(link);
    link.click();
    link.remove();

  } catch (err) {
    console.log(err);
    alert("Download Failed ❌");
  }
};

  return (
    <div className="expense-container">

      <div className="expense-header">

        <h2>Expense Management</h2>

        <input
          className="search-input"
          placeholder="Search expenses..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

        <button
          className="create-btn"
          onClick={() => setShowForm(!showForm)}
        >
          + Create Expense
        </button>

        <button className="export-btn" onClick={exportExpenses}>
          Export PDF
        </button>

        <input
          type="file"
          accept=".xlsx,.xls"
          onChange={handleFileChange}
        />

        <button className="import-btn" onClick={importExpenses}>
          Import Excel
        </button>
        <button className="zip-download-btn" 
        onClick={downloadExpensesZip}>
           Download ZIP
        </button>

      </div>

      
      {showForm && (
        <div className="expense-form">
          <input
            name="category"
            placeholder="Category"
            value={form.category}
            onChange={handleChange}
          />
          <input
            name="description"
            placeholder="Description"
            value={form.description}
            onChange={handleChange}
          />
          <input
            name="amount"
            type="number"
            placeholder="Amount"
            value={form.amount}
            onChange={handleChange}
          />
          <input
            name="expense_date"
            type="date"
            value={form.expense_date}
            onChange={handleChange}
          />
          <button  className="save-btn" onClick={editingId ? updateExpense : createExpense}>
            {editingId ? "Update Expense" : "Save Expense"}
          </button>
        </div>
      )}

      
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Category</th>
            <th>Description</th>
            <th>Amount</th>
            <th>Expense Date</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          {expenses.map((exp) => (
            <tr key={exp.id}>
              <td>{exp.id}</td>
              <td>{exp.category}</td>
              <td>{exp.description}</td>
              <td>₹{exp.amount}</td>
              <td>{exp.expense_date}</td>
              <td>
                <button 
                className="view-btn"
                onClick={() => viewExpense(exp.id)}>View</button>
                <button 
                className="edit-btn"
                onClick={() => editExpense(exp)}>Edit</button>
                <button
                 className="download-btn"
                 onClick={() => downloadExpense(exp.id)}
                >
                   Download
                </button>
                <button
                  className="delete-btn"
                  onClick={() => deleteExpense(exp.id)}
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

export default Expenses;