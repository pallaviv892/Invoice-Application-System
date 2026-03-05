import { useParams, useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import API from "../api";
import "../styles/ExpenseView.css";

function ExpenseView() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [expense, setExpense] = useState(null);

  useEffect(() => {
    const fetchExpense = async () => {
      try {
        const res = await API.get(`/expense/${id}`);
        setExpense(res.data);
      } catch {
        alert("Failed to load expense ❌");
      }
    };

    fetchExpense();
  }, [id]);

  if (!expense) return <h2 className="loading">Loading...</h2>;

  return (
    <div className="expense-view-container">

      <div className="expense-header">
        <div>
          <h1>Expense #{expense.id}</h1>
        </div>

        <button className="back-btn" onClick={() => navigate("/expenses")}>
          ← Back
        </button>
      </div>

      <div className="expense-card">

        <div className="section">
          <h3>Expense Information</h3>
          <p>Category: {expense.category}</p>
          <p>Description: {expense.description}</p>
          <p>Amount: ₹{expense.amount}</p>
          <p>Date: {expense.expense_date}</p>
        </div>

      </div>
    </div>
  );
}

export default ExpenseView;