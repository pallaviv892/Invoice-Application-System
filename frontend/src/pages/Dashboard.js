import { useEffect, useState } from "react";
import API from "../api";
import "../styles/Dashboard.css";
import { Link } from "react-router-dom";

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";
import { Bar } from "react-chartjs-2";

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

function Dashboard() {
  const [totalIncome, setTotalIncome] = useState(0);
  const [totalExpense, setTotalExpense] = useState(0);
  const [invoices, setInvoices] = useState([]);
  const [monthlyRevenue, setMonthlyRevenue] = useState(
    Array(12).fill(0)
  );

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const invoiceRes = await API.get("/invoices/my-invoices");
      const expenseRes = await API.get("/expenses/my-expenses");
      const invoiceData = invoiceRes.data;
      const expenseData = expenseRes.data;

  
      const income = invoiceData.reduce((sum, inv) => {
        const total =
          inv.quantity *
          inv.unit_price *
          (1 + inv.tax_percentage / 100) *
          (1 - inv.discount_percentage / 100);

        return sum + total;
      }, 0);

      
      const expense = expenseData.reduce(
        (sum, exp) => sum + exp.amount,
        0
      );

      setTotalIncome(income);
      setTotalExpense(expense);

      setInvoices(invoiceData.slice(0, 5));

      
      const monthly = Array(12).fill(0);

      invoiceData.forEach((inv) => {
        const month = new Date(inv.due_date).getMonth();

        const total =
          inv.quantity *
          inv.unit_price *
          (1 + inv.tax_percentage / 100) *
          (1 - inv.discount_percentage / 100);

        monthly[month] += total;
      });

      setMonthlyRevenue(monthly);

    } catch (error) {
      console.log(error);
    }
  };

  const netProfit = totalIncome - totalExpense;

  const chartData = {
    labels: [
      "Jan", "Feb", "Mar", "Apr", "May", "Jun",
      "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ],
    datasets: [
      {
        label: "Revenue",
        data: monthlyRevenue,
        backgroundColor: "#4e73df",
      },
    ],
  };

  return (
    <div className="dashboard-container">
      
      
      <div className="sidebar">
        <h2>Invoice SaaS</h2>
        <Link to="/dashboard">Dashboard</Link>
        <Link to="/invoices">Invoices</Link>
        <Link to="/expenses">Expenses</Link>
      </div>

      
      <div className="dashboard-main">
        <h1>Dashboard Overview</h1>

      
        <div className="card-grid">
          <div className="card">
            <h3>Total Income</h3>
            <p>₹{totalIncome.toFixed(2)}</p>
          </div>

          <div className="card">
            <h3>Total Expense</h3>
            <p>₹{totalExpense.toFixed(2)}</p>
          </div>

          <div className="card">
            <h3>Net Profit</h3>
            <p>₹{netProfit.toFixed(2)}</p>
          </div>
        </div>

        
        <div className="section">
          <h3>Monthly Revenue</h3>
          <Bar data={chartData} />
        </div>

        
        <div className="section">
          <h3>Recent Invoices</h3>
          <ul>
            {invoices.length === 0 ? (
              <p>No invoices yet</p>
            ) : (
              invoices.map((inv) => {
                const total =
                  inv.quantity *
                  inv.unit_price *
                  (1 + inv.tax_percentage / 100) *
                  (1 - inv.discount_percentage / 100);

                return (
                  <li key={inv.id}>
                    {inv.customer_name} - ₹{total.toFixed(2)}
                  </li>
                );
              })
            )}
          </ul>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;