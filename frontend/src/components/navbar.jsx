import { Link, useNavigate } from "react-router-dom";
import "../App.css";

function Navbar() {
  const navigate = useNavigate();
  const userId = localStorage.getItem("user_id");

  const handleLogout = () => {
    localStorage.removeItem("user_id");
    navigate("/");
  };

  return (
    <nav className="navbar">
      <div className="nav-container">
        <Link to="/" className="nav-logo">
          💰 Spendwise
        </Link>
        <ul className="nav-menu">
          {userId ? (
            <>
              <li className="nav-item">
                <Link to="/dashboard" className="nav-link">
                  📊 Dashboard
                </Link>
              </li>
              <li className="nav-item">
                <Link to="/transactions" className="nav-link">
                  💳 Transactions
                </Link>
              </li>
              <li className="nav-item">
                <Link to="/budgets" className="nav-link">
                  📈 Budgets
                </Link>
              </li>
              <li className="nav-item">
                <Link to="/analytics" className="nav-link">
                  📉 Analytics
                </Link>
              </li>
              <li className="nav-item">
                <Link to="/reports" className="nav-link">
                  📄 Reports
                </Link>
              </li>
              <li className="nav-item">
                <a href="#settings" className="nav-link">
                  ⚙️ Settings
                </a>
              </li>
              <li className="nav-item">
                <a href="#help" className="nav-link">
                  ❓ Help
                </a>
              </li>
              <li className="nav-item">
                <button onClick={handleLogout} className="nav-link logout-btn">
                  🚪 Logout
                </button>
              </li>
            </>
          ) : (
            <>
              <li className="nav-item">
                <Link to="/" className="nav-link">
                  🔐 Login
                </Link>
              </li>
              <li className="nav-item">
                <Link to="/register" className="nav-link">
                  ✍️ Register
                </Link>
              </li>
              <li className="nav-item">
                <a href="#help" className="nav-link">
                  ❓ Help
                </a>
              </li>
            </>
          )}
        </ul>
      </div>
    </nav>
  );
}

export default Navbar;