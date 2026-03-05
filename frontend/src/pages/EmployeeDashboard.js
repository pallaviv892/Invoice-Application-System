import { useEffect, useState } from "react";
import API from "../api";
import "../styles/EmployeeDashboard.css";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";

function EmployeeDashboard() {
  const [invoices, setInvoices] = useState([]);
  const [expenses, setExpenses] = useState([]);

  useEffect(() => {
    fetchInvoices();
    fetchExpenses();
  }, []);

  const fetchInvoices = async () => {
    const res = await API.get("/invoices/my-invoices");
    setInvoices(res.data);
  };

  const fetchExpenses = async () => {
    const res = await API.get("/expenses/my-expenses");
    setExpenses(res.data);
  };

  
  const totalRevenue = invoices.reduce(
    (sum, inv) => sum + Number(inv.total_amount || 0),
    0
  );

  const totalExpense = expenses.reduce(
    (sum, exp) => sum + Number(exp.amount || 0),
    0
  );

  const netProfit = totalRevenue - totalExpense;

  const chartData = [
    { name: "Revenue", value: totalRevenue },
    { name: "Expenses", value: totalExpense },
  ];

  return (
    <div className="employee-container">
      <h1>Employee Dashboard</h1>
      <p>Welcome back 👋</p>

      
      <div className="card-container">
        <div className="card revenue">
          <h3>Total Revenue</h3>
          <h2>₹{totalRevenue.toFixed(2)}</h2>
        </div>

        <div className="card expense">
          <h3>Total Expenses</h3>
          <h2>₹{totalExpense.toFixed(2)}</h2>
        </div>

        <div className="card profit">
          <h3>Net Profit</h3>
          <h2>₹{netProfit.toFixed(2)}</h2>
        </div>
      </div>

      
      <div className="chart-box">
        <h3>Financial Overview</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="value" fill="#5a67d8" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      
      <div className="employee-actions">
        <a href="/invoices" className="emp-btn">
          + Create Invoice
        </a>

        <a href="/expenses" className="emp-btn">
          + Add Expense
        </a>
      </div>
    </div>
  );
}

export default EmployeeDashboard;
