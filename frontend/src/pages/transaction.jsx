import { useState, useEffect } from "react";
import API from "../api/api";

function Transaction() {
  const userId = localStorage.getItem("user_id");

  const [form, setForm] = useState({
    type: "expense",
    category: "",
    amount: "",
    date: "",
    description: "",
    payment_method: "cash",
  });

  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [categoryAnalysis, setCategoryAnalysis] = useState({});

  const categories = {
    expense: ["Food", "Travel", "Entertainment", "Utilities", "Shopping", "Health", "Education", "Other"],
    income: ["Salary", "Freelance", "Investment", "Bonus", "Gift", "Other"],
  };

  useEffect(() => {
    fetchTransactions();
  }, []);

  const fetchTransactions = async () => {
    try {
      const res = await API.get(`/transactions/?user_id=${userId}`);
      setTransactions(res.data);
      analyzeCategories(res.data);
    } catch (err) {
      console.error(err);
      setError("Failed to load transactions");
    }
  };

  const analyzeCategories = (data) => {
    const analysis = {};
    data.forEach((t) => {
      const cat = t.category;
      if (!analysis[cat]) {
        analysis[cat] = { count: 0, total: 0 };
      }
      analysis[cat].count += 1;
      analysis[cat].total += t.amount;
    });
    setCategoryAnalysis(analysis);
  };

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await API.post(`/transactions/?user_id=${userId}`, form);
      setForm({ type: "expense", category: "", amount: "", date: "", description: "", payment_method: "cash" });
      fetchTransactions();
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to add transaction");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const topCategories = Object.entries(categoryAnalysis)
    .sort((a, b) => b[1].total - a[1].total)
    .slice(0, 5);

  return (
    <div className="container" style={{ paddingTop: "40px", paddingBottom: "40px" }}>
      <h1>💸 Transactions</h1>

      <div className="card">
        <h2 className="section-title">Add New Transaction</h2>
        {error && <p className="error-message">{error}</p>}
        <form onSubmit={handleSubmit}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px" }}>
            <div>
              <label style={{ display: "block", marginBottom: "8px", fontWeight: "500", color: "#333" }}>Type</label>
              <select name="type" value={form.type} onChange={handleChange} required>
                <option value="expense">Expense</option>
                <option value="income">Income</option>
              </select>
            </div>
            <div>
              <label style={{ display: "block", marginBottom: "8px", fontWeight: "500", color: "#333" }}>Category</label>
              <select name="category" value={form.category} onChange={handleChange} required>
                <option value="">Select Category</option>
                {categories[form.type].map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label style={{ display: "block", marginBottom: "8px", fontWeight: "500", color: "#333" }}>Amount</label>
              <input
                type="number"
                name="amount"
                placeholder="Enter amount"
                value={form.amount}
                onChange={handleChange}
                required
              />
            </div>
            <div>
              <label style={{ display: "block", marginBottom: "8px", fontWeight: "500", color: "#333" }}>Date</label>
              <input
                type="date"
                name="date"
                value={form.date}
                onChange={handleChange}
                required
              />
            </div>
          </div>
          <div>
            <label style={{ display: "block", marginBottom: "8px", fontWeight: "500", color: "#333" }}>Description (Optional)</label>
            <input
              type="text"
              name="description"
              placeholder="Add a note about this transaction"
              value={form.description}
              onChange={handleChange}
            />
          </div>
          <button type="submit" disabled={loading} style={{ marginTop: "16px" }}>
            {loading ? "Adding..." : "➕ Add Transaction"}
          </button>
        </form>
      </div>

      {/* Category Analysis */}
      {topCategories.length > 0 && (
        <div className="card" style={{ marginTop: "40px" }}>
          <h2 className="section-title">📊 Category Breakdown</h2>
          <div className="insights-grid">
            {topCategories.map(([cat, data]) => (
              <div key={cat} className="insight-card">
                <h3 style={{ color: "#667eea", marginTop: 0 }}>{cat}</h3>
                <p style={{ fontSize: "18px", fontWeight: "700", color: "#667eea", margin: "12px 0" }}>
                  ₹{data.total.toLocaleString()}
                </p>
                <p style={{ fontSize: "13px", color: "#999" }}>
                  {data.count} transaction{data.count > 1 ? "s" : ""}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* All Transactions */}
      <div className="card" style={{ marginTop: "40px" }}>
        <h2 className="section-title">All Transactions</h2>
        {transactions.length === 0 ? (
          <div style={{ textAlign: "center", padding: "40px 20px", color: "#999" }}>
            <p style={{ fontSize: "16px" }}>🎯 No transactions yet.</p>
            <p style={{ fontSize: "14px" }}>Start by adding your first transaction above to begin tracking your finances.</p>
          </div>
        ) : (
          transactions.map((t) => (
            <div key={t.id} className="transaction-item">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div>
                  <p style={{ margin: "0 0 4px 0", fontWeight: "600", color: "#1a1a1a" }}>
                    {t.category}
                    {t.type === "income" && <span className="badge badge-success">Income</span>}
                    {t.type === "expense" && <span className="badge badge-warning">Expense</span>}
                  </p>
                  <p style={{ margin: "0 0 4px 0", fontSize: "13px", color: "#999" }}>
                    {new Date(t.date).toLocaleDateString("en-IN")}
                  </p>
                  {t.description && <p style={{ margin: "4px 0 0 0", fontSize: "13px", color: "#666", fontStyle: "italic" }}>
                    {t.description}
                  </p>}
                </div>
                <div style={{ textAlign: "right" }}>
                  <p style={{ margin: "0", fontSize: "18px", fontWeight: "700", color: t.type === "income" ? "#10b981" : "#ef4444" }}>
                    {t.type === "income" ? "+" : "-"}₹{t.amount.toLocaleString()}
                  </p>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default Transaction;