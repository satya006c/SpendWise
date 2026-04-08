import { useEffect, useState } from "react";
import API from "../api/api";

function Reports() {
  const userId = localStorage.getItem("user_id");
  const [forecasts, setForecasts] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchReportsData();
  }, []);

  const fetchReportsData = async () => {
    try {
      setLoading(true);

      try {
        const forecastRes = await API.get(
          `/forecast/spending-forecast?user_id=${userId}&months=6`
        );
        setForecasts(forecastRes.data);
      } catch (err) {
        console.log("Forecasts not available", err);
      }

      try {
        const recRes = await API.get(
          `/recommendations/personalized?user_id=${userId}`
        );
        setRecommendations(recRes.data);
      } catch (err) {
        console.log("Recommendations not available", err);
      }
    } catch (err) {
      console.error("Error fetching reports:", err);
      setError("Failed to load reports data");
    } finally {
      setLoading(false);
    }
  };

  const getPriorityClass = (priority) => {
    if (!priority) return "priority-low";
    const p = priority.toLowerCase();
    if (p === "high") return "priority-high";
    if (p === "medium") return "priority-medium";
    return "priority-low";
  };

  const getPriorityIcon = (priority) => {
    if (!priority) return "📌";
    const p = priority.toLowerCase();
    if (p === "high") return "🚨";
    if (p === "medium") return "⚠️";
    return "💡";
  };

  if (loading) {
    return (
      <div className="page reports-page">
        <div className="loading-box">Loading reports...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="page reports-page">
        <div className="error-box">Error: {error}</div>
      </div>
    );
  }

  return (
    <div className="page reports-page">
      <div className="reports-header">
        <h1>📄 Smart Reports</h1>
        <p>
          Get future spending forecasts and personalized financial
          recommendations.
        </p>
      </div>

      {/* Forecast Section */}
      {forecasts.length > 0 && (
        <div className="reports-section">
          <div className="section-head">
            <h2>📈 Spending Forecast</h2>
            <span className="section-badge">Next 6 Months</span>
          </div>

          <div className="forecast-grid">
            {forecasts.map((forecast, index) => (
              <div className="forecast-card" key={index}>
                <div className="forecast-icon">📅</div>
                <h3>Month {forecast.month}</h3>
                <p className="forecast-amount">
                  ${forecast.predicted_spending?.toFixed(2) || "0.00"}
                </p>
                <span className="forecast-label">Predicted Spending</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations Section */}
      {recommendations.length > 0 && (
        <div className="reports-section">
          <div className="section-head">
            <h2>🧠 Personalized Recommendations</h2>
            <span className="section-badge">AI Insights</span>
          </div>

          <div className="recommendations-grid">
            {recommendations.map((rec, index) => (
              <div className="recommendation-card" key={index}>
                <div className="recommendation-top">
                  <span className="recommendation-icon">
                    {getPriorityIcon(rec.priority)}
                  </span>
                  <span className={`priority-badge ${getPriorityClass(rec.priority)}`}>
                    {rec.priority || "Low"} Priority
                  </span>
                </div>

                <h3>{rec.title}</h3>
                <p className="recommendation-description">{rec.description}</p>

                <div className="recommendation-action">
                  <strong>Suggested Action:</strong>
                  <p>{rec.action}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Empty State */}
      {forecasts.length === 0 && recommendations.length === 0 && (
        <div className="empty-reports">
          <div className="empty-icon">📭</div>
          <h2>No Reports Available</h2>
          <p>
            Add some transactions to generate spending forecasts and smart
            recommendations.
          </p>
        </div>
      )}
    </div>
  );
}

export default Reports;