import { Navigate } from "react-router-dom";

function PrivateRoute({ children, roles }) {

  const token = localStorage.getItem("token");
  const role = localStorage.getItem("role");


  if (!token) {
    return <Navigate to="/" />;
  }

  if (roles && !roles.includes(role)) {
    
  
    if (role === "admin") {
      return <Navigate to="/admin-dashboard" />;
    }

    if (role === "manager") {
      return <Navigate to="/dashboard" />;
    }

    if (role === "employee") {
      return <Navigate to="/employee-dashboard" />;
    }

    return <Navigate to="/" />;
  }

  return children;
}

export default PrivateRoute;