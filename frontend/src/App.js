import { BrowserRouter, Routes, Route } from "react-router-dom";
import Notifications from "./pages/Notifications";
import Login from "./pages/Login";
import Register from "./pages/Register";

import Dashboard from "./pages/Dashboard";
import AdminDashboard from "./pages/AdminDashboard";
import EmployeeDashboard from "./pages/EmployeeDashboard";

import Invoices from "./pages/Invoices";
import Expenses from "./pages/Expenses";

import InvoiceView from "./pages/InvoiceView";
import ExpenseView from "./pages/ExpenseView";

import Employees from "./pages/Employees";

import Navbar from "./components/Navbar";
import PrivateRoute from "./components/PrivateRoute";

function App() {
  return (
    <BrowserRouter>

      
      {localStorage.getItem("token") && <Navbar />}

      <Routes>

        
        <Route path="/" element={<Login />} />
        <Route path="/register" element={<Register />} />

        

       
        <Route
          path="/admin-dashboard"
          element={
            <PrivateRoute roles={["admin"]}>
              <AdminDashboard />
            </PrivateRoute>
          }
        />

        <Route
          path="/dashboard"
          element={
            <PrivateRoute roles={["manager"]}>
              <Dashboard />
            </PrivateRoute>
          }
        />
        <Route
             path="/notifications"
             element={
                <PrivateRoute roles={["manager", "employee", "admin"]}>
                  <Notifications />
                </PrivateRoute>
            }
        />
        
        <Route
          path="/employee-dashboard"
          element={
            <PrivateRoute roles={["employee"]}>
              <EmployeeDashboard />
            </PrivateRoute>
          }
        />

       

        <Route
          path="/invoices"
          element={
            <PrivateRoute roles={["manager", "employee"]}>
              <Invoices />
            </PrivateRoute>
          }
        />

        <Route
          path="/expenses"
          element={
            <PrivateRoute roles={["manager", "employee"]}>
              <Expenses />
            </PrivateRoute>
          }
        />

        <Route
          path="/invoice-view/:id"
          element={
            <PrivateRoute roles={["manager", "employee"]}>
              <InvoiceView />
            </PrivateRoute>
          }
        />

        <Route
          path="/expense-view/:id"
          element={
            <PrivateRoute roles={["manager", "employee"]}>
              <ExpenseView />
            </PrivateRoute>
          }
        />

       
        <Route
          path="/employees"
          element={
            <PrivateRoute roles={["manager"]}>
              <Employees />
            </PrivateRoute>
          }
        />

      </Routes>
    </BrowserRouter>
  );
}

export default App;