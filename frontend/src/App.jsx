import { Routes, Route } from "react-router-dom";
import Login from "./pages/login";
import Register from "./pages/register";
import Dashboard from "./pages/dashboard";
import Transaction from "./pages/transaction";
import Budgets from "./pages/budgets";
import Analytics from "./pages/analytics";
import Reports from "./pages/reports";
import Settings from "./pages/settings";
import Help from "./pages/help";
import Navbar from "./components/navbar";
import ProtectedRoute from "./components/ProtectedRoute";

function App() {
  return (
    <div className="app-shell">
      <Navbar />
      <main className="app-content">
        <Routes>
          {/* Public Routes */}
          <Route path="/" element={<Login />} />
          <Route path="/register" element={<Register />} />

          {/* Protected Routes */}
          <Route
            path="/dashboard"
            element={<ProtectedRoute element={<Dashboard />} />}
          />
          <Route
            path="/transactions"
            element={<ProtectedRoute element={<Transaction />} />}
          />
          <Route
            path="/budgets"
            element={<ProtectedRoute element={<Budgets />} />}
          />
          <Route
            path="/analytics"
            element={<ProtectedRoute element={<Analytics />} />}
          />
          <Route
            path="/reports"
            element={<ProtectedRoute element={<Reports />} />}
          />
          <Route
            path="/settings"
            element={<ProtectedRoute element={<Settings />} />}
          />
          <Route
            path="/help"
            element={<ProtectedRoute element={<Help />} />}
          />
        </Routes>
      </main>
    </div>
  );
}

export default App;