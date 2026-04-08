import { useState, useEffect } from "react";
import API from "../api/api";

function Budgets() {
  const userId = localStorage.getItem("user_id");

  const [form, setForm] = useState({
    category: "",
    monthly_limit: "",
    month: new Date().getMonth() + 1,
    year: new Date().getFullYear(),
  });

  const [budgets, setBudgets] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const categories = ["Food", "Travel", "Entertainment", "Utilities", "Shopping", "Health", "Education", "Other"];

  useEffect(() => {
    fetchBudgets();
    fetchTransactions();
  }, []);

  const fetchBudgets = async () => {
    try {
      const res = await API.get(`/budgets/?user_id=${userId}`);
      setBudgets(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchTransactions = async () => {
    try {
      const res = await API.get(`/transactions/?user_id=${userId}`);
      setTransactions(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await API.post(`/budgets/?user_id=${userId}`, form);
      setForm({ category: "", monthly_limit: "", month: new Date().getMonth() + 1, year: new Date().getFullYear() });
      fetchBudgets();
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to add budget");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const calculateSpent = (category) => {
    return transactions
      .filter((t) => t.category === category && t.type === "expense")
      .reduce((sum, t) => sum + t.amount, 0);
  };

  const getProgressColor = (spent, limit) => {
    const percentage = (spent / limit) * 100;
    if (percentage >= 100) return "#ef4444";
    if (percentage >= 80) return "#f59e0b";
    return "#10b981";
  };

  return (
    <div className="container" style={{ paddingTop: "40px", paddingBottom: "40px" }}>
      <h1>🎯 Budget Management</h1>

      <div className="card">
        <h2 className="section-title">Create New Budget</h2>
        {error && <p className="error-message">{error}</p>}
        <form onSubmit={handleSubmit}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px" }}>
            <div>
              <label style={{ display: "block", marginBottom: "8px", fontWeight: "500", color: "#333" }}>Category</label>
              <select name="category" value={form.category} onChange={handleChange} required>
                <option value="">Select Category</option>
                {categories.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label style={{ display: "block", marginBottom: "8px", fontWeight: "500", color: "#333" }}>Monthly Limit (₹)</label>
              <input
                type="number"
                name="monthly_limit"
                placeholder="Enter budget limit"
                value={form.monthly_limit}
                onChange={handleChange}
                required
              />
            </div>
          </div>
          <button type="submit" disabled={loading} style={{ marginTop: "16px" }}>
            {loading ? "Adding..." : "➕ Create Budget"}
          </button>
        </form>
      </div>

      {/* Budget Management */}
      <div className="card" style={{ marginTop: "40px" }}>
        <h2 className="section-title">Your Budgets</h2>
        {budgets.length === 0 ? (
          <div style={{ textAlign: "center", padding: "40px 20px", color: "#999" }}>
            <p style={{ fontSize: "16px" }}>📊 No budgets created yet.</p>
            <p style={{ fontSize: "14px" }}>Create budgets above to track your spending limits and stay in control.</p>
          </div>
        ) : (
          budgets.map((budget) => {
            const spent = calculateSpent(budget.category);
            const remaining = Math.max(0, budget.monthly_limit - spent);
            const percentage = Math.min(100, (spent / budget.monthly_limit) * 100);
            const color = getProgressColor(spent, budget.monthly_limit);

            return (
              <div key={budget.id} style={{ marginBottom: "24px", paddingBottom: "24px", borderBottom: "1px solid #f0f0f0" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "12px" }}>
                  <div>
                    <h3 style={{ margin: "0 0 4px 0", fontSize: "16px", fontWeight: "600", color: "#1a1a1a" }}>
                      {budget.category}
                    </h3>
                    <p style={{ margin: "0", fontSize: "13px", color: "#999" }}>
                      Budget: ₹{budget.monthly_limit.toLocaleString()}
                    </p>
                  </div>
                  <div style={{ textAlign: "right" }}>
                    <p style={{ margin: "0 0 4px 0", fontSize: "18px", fontWeight: "700", color: color }}>
                      ₹{spent.toLocaleString()}
                    </p>
                    <p style={{ margin: "0", fontSize: "13px", color: "#666" }}>
                      {remaining > 0 ? `₹${remaining.toLocaleString()} left` : "Budget exceeded!"}
                    </p>
                  </div>
                </div>

                {/* Progress Bar */}
                <div style={{
                  width: "100%",
                  height: "8px",
                  backgroundColor: "#f0f0f0",
                  borderRadius: "4px",
                  overflow: "hidden",
                  marginBottom: "12px",
                }}>
                  <div
                    style={{
                      width: `${percentage}%`,
                      height: "100%",
                      backgroundColor: color,
                      transition: "width 0.3s ease",
                    }}
                  />
                </div>

                {/* Alert if exceeded */}
                {spent > budget.monthly_limit && (
                  <div className="alert-warning" style={{ marginTop: "12px" }}>
                    <div className="alert-warning-icon">⚠️</div>
                    <div className="alert-warning-content">
                      <h4 style={{ margin: "0 0 2px 0" }}>Budget Exceeded</h4>
                      <p style={{ margin: "0" }}>You've exceeded your budget by ₹{(spent - budget.monthly_limit).toLocaleString()}</p>
                    </div>
                  </div>
                )}

                {/* Warning if near limit */}
                {spent >= budget.monthly_limit * 0.8 && spent <= budget.monthly_limit && (
                  <div className="alert-warning" style={{ marginTop: "12px" }}>
                    <div className="alert-warning-icon">🚨</div>
                    <div className="alert-warning-content">
                      <h4 style={{ margin: "0 0 2px 0" }}>Approaching Limit</h4>
                      <p style={{ margin: "0" }}>You've used {percentage.toFixed(0)}% of your budget</p>
                    </div>
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* Budget Tips */}
      <div className="card" style={{ marginTop: "40px" }}>
        <h2 className="section-title">💡 Budget Tips</h2>
        <div className="insights-grid">
          <div className="insight-card">
            <h3><span className="insight-icon">📋</span> Set Realistic Limits</h3>
            <p>Based on your spending history, set limits that are challenging but achievable. This keeps you motivated.</p>
          </div>
          <div className="insight-card">
            <h3><span className="insight-icon">📅</span> Review Monthly</h3>
            <p>Check your budgets weekly to stay on track. Early corrections prevent overspending at month-end.</p>
          </div>
          <div className="insight-card">
            <h3><span className="insight-icon">🎯</span> Prioritize Categories</h3>
            <p>Set tighter budgets for discretionary spending (entertainment, shopping) and looser for essentials.</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Budgets;