import { Link } from "react-router-dom";
import {
  FaTachometerAlt,
  FaNetworkWired,
  FaShieldAlt,
  FaFileAlt,
  FaCog,
  FaSignOutAlt,
  FaUpload
} from "react-icons/fa";

function Sidebar() {
  return (
    <div
      className="text-white p-3"
      style={{
        width: "250px",
        minHeight: "100vh",
        background: "#111827",
      }}
    >
      <h3 className="mb-4">🛡 NetShield AI</h3>

      <ul className="nav flex-column">

        <li className="nav-item mb-3">
          <Link className="nav-link text-white" to="/dashboard">
            <FaTachometerAlt className="me-2" />
            Dashboard
          </Link>
        </li>

        <li className="nav-item mb-3">
          <Link className="nav-link text-white" to="/upload">
            <FaUpload className="me-2" />
            Upload Dataset
          </Link>
        </li>

        <li className="nav-item mb-3">
          <Link className="nav-link text-white" to="/traffic">
            <FaNetworkWired className="me-2" />
            Network Traffic
          </Link>
        </li>

        <li className="nav-item mb-3">
          <Link className="nav-link text-white" to="/alerts">
            <FaShieldAlt className="me-2" />
            Threat Alerts
          </Link>
        </li>

        <li className="nav-item mb-3">
          <Link className="nav-link text-white" to="/reports">
            <FaFileAlt className="me-2" />
            Reports
          </Link>
        </li>

        <li className="nav-item mb-3">
          <Link className="nav-link text-white" to="/settings">
            <FaCog className="me-2" />
            Settings
          </Link>
        </li>

      </ul>

      <div className="mt-5">
        <button className="btn btn-danger w-100">
          <FaSignOutAlt className="me-2" />
          Logout
        </button>
      </div>
    </div>
  );
}

export default Sidebar;