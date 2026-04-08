import { useEffect, useState } from "react";
import API from "../api/api";

function Dashboard() {
  const userId = localStorage.getItem("user_id");

  const [summary, setSummary] = useState({
    income: 0,
    expense: 0,
    balance: 0,
  });

  const [anomalies, setAnomalies] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [bankMessages, setBankMessages] = useState("");
  const [importLoading, setImportLoading] = useState(false);
  const [importResult, setImportResult] = useState(null);
  const [importError, setImportError] = useState("");

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      // Fetch transactions
      const transRes = await API.get(`/transactions/?user_id=${userId}`);
      const transactions = transRes.data;

      // Calculate summary from transactions
      const income = transactions
        .filter((t) => t.type === "income")
        .reduce((sum, t) => sum + t.amount, 0);

      const expense = transactions
        .filter((t) => t.type === "expense")
        .reduce((sum, t) => sum + t.amount, 0);

      const balance = income - expense;

      setSummary({ income, expense, balance });

      // Try to fetch anomalies
      try {
        const anomaliesRes = await API.get(`/anomalies/unusual-transactions?user_id=${userId}`);
        setAnomalies(anomaliesRes.data);
      } catch (err) {
        console.log("Anomalies endpoint not available", err);
      }

      // Try to fetch recommendations
      try {
        const recsRes = await API.get(`/recommendations/personalized?user_id=${userId}`);
        setRecommendations(recsRes.data);
      } catch (err) {
        console.log("Recommendations endpoint not available", err);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleImportMessages = async () => {
    setImportError("");
    setImportResult(null);

    const messages = bankMessages
      .split("\n")
      .map((msg) => msg.trim())
      .filter(Boolean);

    if (!messages.length) {
      setImportError("Please paste at least one bank message to import.");
      return;
    }

    setImportLoading(true);
    try {
      const res = await API.post("/bank/import-messages", {
        user_id: Number(userId),
        messages,
      });
      setImportResult(res.data);
      setBankMessages("");
      await fetchDashboardData();
    } catch (err) {
      console.error(err);
      setImportError(
        err.response?.data?.detail || "Unable to import bank messages. Check the server and try again."
      );
    } finally {
      setImportLoading(false);
    }
  };

  // Calculate spending percentage
  const spendingPercentage = summary.income > 0 ? ((summary.expense / summary.income) * 100).toFixed(1) : 0;
  const savingsRate = summary.income > 0 ? ((summary.balance / summary.income) * 100).toFixed(1) : 0;

  return (
    <div className="container" style={{ paddingTop: "40px", paddingBottom: "40px" }}>
      <h1>💰 Financial Dashboard</h1>

      {/* Main Summary Cards */}
      <div className="dashboard-grid">
        <div className="summary-card income">
          <h3>Total Income</h3>
          <p>₹{summary.income.toLocaleString()}</p>
        </div>
        <div className="summary-card expense">
          <h3>Total Expenses</h3>
          <p>₹{summary.expense.toLocaleString()}</p>
        </div>
        <div className="summary-card balance">
          <h3>Available Balance</h3>
          <p>₹{summary.balance.toLocaleString()}</p>
        </div>
      </div>

      <div className="card" style={{ marginTop: "40px" }}>
        <h2 className="section-title">🏦 Bank Message Import</h2>
        <p>Paste your bank or SMS messages below to automatically add transactions and update bill records.</p>
        <textarea
          value={bankMessages}
          onChange={(e) => setBankMessages(e.target.value)}
          rows={8}
          placeholder="Paste each bank message on a new line..."
          style={{
            width: "100%",
            padding: "16px",
            borderRadius: "12px",
            border: "1px solid #ddd",
            resize: "vertical",
            fontSize: "14px",
            marginTop: "16px",
            boxSizing: "border-box",
          }}
        />
        {importError && (
          <p style={{ color: "#b91c1c", marginTop: "12px" }}>{importError}</p>
        )}
        <button
          type="button"
          onClick={handleImportMessages}
          disabled={importLoading}
          style={{ marginTop: "16px", width: "auto" }}
        >
          {importLoading ? "Importing..." : "Import Bank Messages"}
        </button>
        {importResult && (
          <div style={{ marginTop: "20px", color: "#064e3b" }}>
            <p>Imported {importResult.transactions.length} transaction(s) and updated {importResult.bills.length} bill(s).</p>
          </div>
        )}
      </div>

      {/* Health Metrics */}
      <div className="card" style={{ marginTop: "40px" }}>
        <h2 className="section-title">📊 Financial Health</h2>
        <div className="stats-row">
          <div className="stat-box">
            <div className="stat-label">Spending Rate</div>
            <div className="stat-value">{spendingPercentage}%</div>
            <div className={`stat-trend ${spendingPercentage > 80 ? "negative" : ""}`}>
              {spendingPercentage <= 80 ? "✓ Healthy" : "⚠ High spending"}
            </div>
          </div>
          <div className="stat-box">
            <div className="stat-label">Savings Rate</div>
            <div className="stat-value">{savingsRate}%</div>
            <div className="stat-trend">
              {savingsRate >= 20 ? "✓ Good savings" : "⚠ Low savings"}
            </div>
          </div>
          <div className="stat-box">
            <div className="stat-label">Monthly Trend</div>
            <div className="stat-value">📈</div>
            <div className="stat-trend">Track your growth</div>
          </div>
        </div>
      </div>

      {/* Anomalies Section */}
      {anomalies.length > 0 && (
        <div className="card" style={{ marginTop: "40px" }}>
          <h2 className="section-title">🔍 Anomalies Detected</h2>
          {anomalies.map((anomaly, idx) => (
            <div key={idx} className="alert-warning">
              <div className="alert-warning-icon">⚠️</div>
              <div className="alert-warning-content">
                <h4>Unusual Spending Pattern</h4>
                <p>{anomaly.description || "You have unusual spending in this category this month."}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="card" style={{ marginTop: "40px" }}>
        <h2 className="section-title">💡 Smart Insights</h2>
        <div className="insights-grid">
          <div className="insight-card">
            <h3><span className="insight-icon">🎯</span> Budget Optimization</h3>
            <p>
              Your spending patterns suggest reallocating 15% from discretionary expenses to savings for better financial stability.
            </p>
          </div>
          <div className="insight-card">
            <h3><span className="insight-icon">📈</span> Growth Opportunity</h3>
            <p>
              Based on your savings rate, you could build an emergency fund of 3-6 months in {Math.ceil(summary.balance / 10000 * 12)} months.
            </p>
          </div>
          <div className="insight-card">
            <h3><span className="insight-icon">🛡️</span> Risk Assessment</h3>
            <p>
              {spendingPercentage > 80
                ? "Your spending rate is high. Consider reducing non-essential expenses to build financial security."
                : "Your spending is well-controlled. Maintain this discipline for long-term financial health."}
            </p>
          </div>
          <div className="insight-card">
            <h3><span className="insight-icon">💎</span> Investment Potential</h3>
            <p>
              With your current savings rate, you could start investing in mutual funds or fixed deposits for passive income.
            </p>
          </div>
          <div className="insight-card">
            <h3><span className="insight-icon">🎁</span> Savings Goal</h3>
            <p>
              Set a realistic savings goal of ₹{(summary.income * 0.2).toLocaleString()} per month to secure your financial future.
            </p>
          </div>
          <div className="insight-card">
            <h3><span className="insight-icon">⚡</span> Quick Win</h3>
            <p>
              Track your daily expenses for the next week. You'll likely find 5-10% in savings opportunities you didn't notice.
            </p>
          </div>
        </div>
      </div>

      {/* Recommendations */}
      {recommendations.length > 0 && (
        <div className="card" style={{ marginTop: "40px" }}>
          <h2 className="section-title">🎯 Personalized Recommendations</h2>
          {recommendations.map((rec, idx) => (
            <div key={idx} className="alert-success">
              <div className="alert-success-icon">✓</div>
              <div className="alert-success-content">
                <h4>{rec.title || `Recommendation ${idx + 1}`}</h4>
                <p>{rec.description || rec.action || "Implement this strategy to improve your financial health."}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Smart Features */}
      <div className="card" style={{ marginTop: "40px" }}>
        <h2 className="section-title">🚀 Smart Features</h2>
        <div className="recommendation-box">
          <span className="tip-badge">💡 PRO TIP</span>
          <h3>Create Budget Categories</h3>
          <p>
            Set monthly budgets for Food, Travel, Entertainment, and Utilities. Spendwise will alert you when you're approaching limits and suggest areas to cut back. This simple step has helped users save up to 30% monthly!
          </p>
        </div>
        <div className="recommendation-box" style={{ marginTop: "20px" }}>
          <span className="tip-badge">📊 DATA INSIGHT</span>
          <h3>Behavioral Analysis</h3>
          <p>
            Our system analyzes your spending patterns to identify trends. Most users spend 40% more on weekends—be mindful and plan accordingly for better control over your finances.
          </p>
        </div>
      </div>

      {/* Call to Action */}
      <div className="card" style={{ marginTop: "40px", background: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)", color: "white" }}>
        <h2 style={{ color: "white", marginTop: 0 }}>Start Your Financial Journey Today 🌟</h2>
        <p style={{ color: "rgba(255,255,255,0.9)" }}>
          Add your transactions and budgets to get personalized insights, anomaly detection, and AI-powered recommendations. 
          Take control of your finances and build wealth intelligently.
        </p>
      </div>
    </div>
  );
}

export default Dashboard;