import { useState, useEffect } from "react";

function Settings() {
  const [settings, setSettings] = useState({
    fullName: "",
    email: "",
    currency: "USD",
    theme: "Light",
    monthlyBudget: "",
    notifications: true,
    emailAlerts: false,
  });

  useEffect(() => {
    const savedSettings = localStorage.getItem("spendwise_settings");
    if (savedSettings) {
      setSettings(JSON.parse(savedSettings));
    } else {
      setSettings((prev) => ({
        ...prev,
        fullName: localStorage.getItem("user_name") || "",
        email: localStorage.getItem("user_email") || "",
      }));
    }
  }, []);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setSettings({
      ...settings,
      [name]: type === "checkbox" ? checked : value,
    });
  };

  const handleSave = () => {
    localStorage.setItem("spendwise_settings", JSON.stringify(settings));
    alert("✅ Settings saved successfully!");
  };

  return (
    <div className="page settings-page">
      <div className="settings-header">
        <h1>⚙️ Settings</h1>
        <p>Customize your SpendWise experience and financial preferences.</p>
      </div>

      <div className="settings-grid">
        {/* Profile Section */}
        <div className="settings-card">
          <h2>👤 Profile Settings</h2>

          <label>Full Name</label>
          <input
            type="text"
            name="fullName"
            value={settings.fullName}
            onChange={handleChange}
            placeholder="Enter your full name"
          />

          <label>Email Address</label>
          <input
            type="email"
            name="email"
            value={settings.email}
            onChange={handleChange}
            placeholder="Enter your email"
          />
        </div>

        {/* Preferences */}
        <div className="settings-card">
          <h2>🎨 Preferences</h2>

          <label>Currency</label>
          <select
            name="currency"
            value={settings.currency}
            onChange={handleChange}
          >
            <option value="USD">USD ($)</option>
            <option value="INR">INR (₹)</option>
            <option value="EUR">EUR (€)</option>
            <option value="GBP">GBP (£)</option>
          </select>

          <label>Theme</label>
          <select
            name="theme"
            value={settings.theme}
            onChange={handleChange}
          >
            <option value="Light">Light</option>
            <option value="Dark">Dark</option>
            <option value="System">System Default</option>
          </select>

          <label>Monthly Budget</label>
          <input
            type="number"
            name="monthlyBudget"
            value={settings.monthlyBudget}
            onChange={handleChange}
            placeholder="Enter your monthly budget"
          />
        </div>

        {/* Notifications */}
        <div className="settings-card full-width-card">
          <h2>🔔 Notifications</h2>

          <div className="toggle-row">
            <span>Enable App Notifications</span>
            <label className="switch">
              <input
                type="checkbox"
                name="notifications"
                checked={settings.notifications}
                onChange={handleChange}
              />
              <span className="slider"></span>
            </label>
          </div>

          <div className="toggle-row">
            <span>Email Alerts for Spending Insights</span>
            <label className="switch">
              <input
                type="checkbox"
                name="emailAlerts"
                checked={settings.emailAlerts}
                onChange={handleChange}
              />
              <span className="slider"></span>
            </label>
          </div>
        </div>
      </div>

      <div className="settings-save">
        <button onClick={handleSave}>💾 Save Settings</button>
      </div>
    </div>
  );
}

export default Settings;