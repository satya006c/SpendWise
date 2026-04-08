import { useState } from "react";
import { useNavigate } from "react-router-dom";
import API from "../api/api";

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (!email || !password) {
      setError("Please enter both email and password");
      return;
    }

    setLoading(true);

    try {
      const res = await API.post("/auth/login", {
        email: email,
        password: password,
      });

      // Store user_id and token in localStorage
      localStorage.setItem("user_id", res.data.user_id);
      localStorage.setItem("token", res.data.access_token);

      // Redirect to dashboard
      navigate("/dashboard");
    } catch (err) {
      if (!err.response) {
        setError("❌ Cannot connect to backend. Make sure the server is running at http://127.0.0.1:8000");
      } else if (err.response?.status === 401) {
        setError("Invalid email or password");
      } else {
        setError(err.response?.data?.detail || "Login failed. Please try again.");
      }
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container auth-container">
      <div className="card auth-card">
        <h2>Welcome to Spendwise 💰</h2>
        <p style={{ textAlign: "center", color: "#666", marginBottom: "24px", fontSize: "14px" }}>
          Your personal financial intelligence system
        </p>
        {error && <p className="error-message">{error}</p>}
        <form onSubmit={handleSubmit}>
          <input
            type="email"
            placeholder="Email address"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            disabled={loading}
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            disabled={loading}
          />
          <button type="submit" disabled={loading}>
            {loading ? "Logging in..." : "Login"}
          </button>
        </form>
        <p className="auth-footer">
          Don't have an account? <button className="link-btn" onClick={() => navigate("/register")} disabled={loading}>Register here</button>
        </p>

        {/* Demo Tip */}
        <div style={{
          marginTop: "24px",
          padding: "12px",
          backgroundColor: "#f0fdf4",
          border: "1px solid #bbf7d0",
          borderRadius: "8px",
          fontSize: "12px",
          color: "#166534",
          textAlign: "center"
        }}>
          💡 <strong>Demo Tip:</strong> Use your registered email and password to login
        </div>
      </div>
    </div>
  );
}

export default Login;