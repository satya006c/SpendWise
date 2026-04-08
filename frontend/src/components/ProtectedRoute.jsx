import { Navigate } from "react-router-dom";

function ProtectedRoute({ element }) {
  const userId = localStorage.getItem("user_id");

  // If not logged in, redirect to login page
  if (!userId) {
    return <Navigate to="/" replace />;
  }

  // If logged in, render the component
  return element;
}

export default ProtectedRoute;
