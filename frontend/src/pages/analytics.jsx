import { useEffect, useState } from "react";
import API from "../api/api";

function Analytics() {
  const userId = localStorage.getItem("user_id");
  const [monthlySummary, setMonthlySummary] = useState(null);
  const [categorySpending, setCategorySpending] = useState([]);
  const [yearlyTrends, setYearlyTrends] = useState([]);
  const [topCategories, setTopCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchAnalyticsData();
  }, []);

  const fetchAnalyticsData = async () => {
    try {
      setLoading(true);
      const currentDate = new Date();
      const year = currentDate.getFullYear();
      const month = currentDate.getMonth() + 1;

      const summaryRes = await API.get(
        `/analytics/monthly-summary?user_id=${userId}&year=${year}&month=${month}`
      );
      setMonthlySummary(summaryRes.data);

      const categoryRes = await API.get(
        `/analytics/category-spending?user_id=${userId}&year=${year}&month=${month}`
      );
      setCategorySpending(categoryRes.data);

      const trendsRes = await API.get(
        `/analytics/yearly-trends?user_id=${userId}&year=${year}`
      );
      setYearlyTrends(trendsRes.data);

      const topRes = await API.get(`/analytics/top-categories?user_id=${userId}`);
      setTopCategories(topRes.data);
    } catch (err) {
      console.error("Error fetching analytics:", err);
      setError("Failed to load analytics data");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="page analytics-page">
        <div className="loading-box">Loading analytics...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="page analytics-page">
        <div className="error-box">Error: {error}</div>
      </div>
    );
  }

  return (
    <div className="page analytics-page">
      <div className="analytics-header">
        <h1>📊 Financial Analytics</h1>
        <p>Track your income, expenses, and spending patterns clearly.</p>
      </div>

      {/* Summary Cards */}
      {monthlySummary && (
        <div className="summary-grid">
          <div className="summary-card income">
            <h3>Total Income</h3>
            <p>${monthlySummary.total_income?.toFixed(2) || "0.00"}</p>
          </div>

          <div className="summary-card expense">
            <h3>Total Expenses</h3>
            <p>${monthlySummary.total_expenses?.toFixed(2) || "0.00"}</p>
          </div>

          <div className="summary-card balance">
            <h3>Net Balance</h3>
            <p>${monthlySummary.net_balance?.toFixed(2) || "0.00"}</p>
          </div>
        </div>
      )}

      <div className="analytics-grid">
        {/* Category Spending */}
        <div className="analytics-card">
          <h2>💸 Category Spending</h2>
          {categorySpending.length > 0 ? (
            <ul className="styled-list">
              {categorySpending.map((cat, index) => (
                <li key={index}>
                  <span>{cat.category}</span>
                  <strong>${cat.amount?.toFixed(2) || "0.00"}</strong>
                </li>
              ))}
            </ul>
          ) : (
            <p className="empty-text">No category spending data available.</p>
          )}
        </div>

        {/* Top Categories */}
        <div className="analytics-card">
          <h2>🔥 Top Spending Categories</h2>
          {topCategories.length > 0 ? (
            <ul className="styled-list">
              {topCategories.map((cat, index) => (
                <li key={index}>
                  <span>{cat.category}</span>
                  <strong>${cat.amount?.toFixed(2) || "0.00"}</strong>
                </li>
              ))}
            </ul>
          ) : (
            <p className="empty-text">No top category data available.</p>
          )}
        </div>
      </div>

      {/* Yearly Trends */}
      <div className="analytics-card full-width">
        <h2>📈 Yearly Trends</h2>
        {yearlyTrends.length > 0 ? (
          <div className="trend-list">
            {yearlyTrends.map((trend, index) => (
              <div className="trend-item" key={index}>
                <div className="trend-month">{trend.month}</div>
                <div className="trend-values">
                  <span className="trend-income">
                    Income: ${trend.income?.toFixed(2) || "0.00"}
                  </span>
                  <span className="trend-expense">
                    Expenses: ${trend.expenses?.toFixed(2) || "0.00"}
                  </span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="empty-text">No yearly trend data available.</p>
        )}
      </div>
    </div>
  );
}

export default Analytics;