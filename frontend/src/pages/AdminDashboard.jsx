
import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  LayoutDashboard,
  Users,
  Activity,
  HeartPulse,
  LogOut,
  Menu,
  X,
  Bell,
  Search,
  UserRound,
  TrendingUp,
  ClipboardList,
  ShieldCheck,
  RefreshCw,
  Database,
  AlertCircle,
  CheckCircle2,
  Clock3,
  ChevronRight,
  Stethoscope,
  FileText,
} from "lucide-react";

import api, { logoutUser, getCurrentUser } from "../services/api";
import "./AdminDashboard.css";

const diseaseModules = [
  { name: "Diabetes", description: "Diabetes risk prediction", icon: Activity },
  { name: "Kidney Disease", description: "Kidney disease prediction", icon: HeartPulse },
  { name: "Heart Disease", description: "Cardiovascular risk prediction", icon: HeartPulse },
  { name: "Liver Disease", description: "Liver disease prediction", icon: Stethoscope },
];

const menuItems = [
  { name: "Overview", icon: LayoutDashboard },
  { name: "Patients", icon: Users },
  { name: "Predictions", icon: ClipboardList },
  { name: "Analytics", icon: TrendingUp },
  { name: "Profile", icon: UserRound },
];

function formatDate(value) {
  if (!value) return "—";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return "—";

  return date.toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function getDisplayName(user) {
  return (
    user?.full_name ||
    user?.name ||
    user?.username ||
    user?.email?.split("@")[0] ||
    "Admin"
  );
}

function AdminDashboard() {
  const navigate = useNavigate();

  const [user, setUser] = useState(null);

  const [stats, setStats] = useState({
    patients: 0,
    predictions: 0,
    diseases: 4,
    recent: [],
    allPredictions: [],
    allPatients: [],
  });

  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [activeTab, setActiveTab] = useState("Overview");
  const [searchTerm, setSearchTerm] = useState("");

  // --------------------------------------------------
  // LOAD ADMIN DASHBOARD DATA
  // --------------------------------------------------

  const loadDashboard = async (showLoader = true) => {
    if (showLoader) setLoading(true);

    setError("");

    try {
      const currentUser = await getCurrentUser();
      setUser(currentUser);

      if (currentUser?.role && currentUser.role !== "admin") {
        navigate("/patient/dashboard", { replace: true });
        return;
      }

      // Current backend endpoint:
      // GET /api/predictions/admin/all
      const predictionResponse = await api.get(
        "/predictions/admin/all"
      );

      const predictions = Array.isArray(predictionResponse.data)
        ? predictionResponse.data
        : [];

      // This endpoint is optional. If it does not exist,
      // patient count will be calculated from predictions.
      let patients = [];

      try {
        const patientResponse = await api.get("/admin/users");

        patients = Array.isArray(patientResponse.data)
          ? patientResponse.data
          : patientResponse.data?.users || [];
      } catch (patientError) {
        console.warn(
          "Admin users endpoint is not available:",
          patientError
        );
      }

      const uniquePatientIds = new Set(
        predictions
          .map((item) => item.patient_id)
          .filter((id) => id !== null && id !== undefined)
      );

      const patientCount =
        patients.length > 0 ? patients.length : uniquePatientIds.size;

      setStats({
        patients: patientCount,
        predictions: predictions.length,
        diseases: 4,
        recent: predictions.slice(0, 5),
        allPredictions: predictions,
        allPatients: patients,
      });
    } catch (err) {
      console.error("Admin dashboard error:", err);

      setError(
        err.response?.data?.detail ||
          "Unable to load dashboard data. Please check your login and backend."
      );
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  // --------------------------------------------------
  // REFRESH
  // --------------------------------------------------

  const handleRefresh = () => {
    setRefreshing(true);
    loadDashboard(false);
  };

  // --------------------------------------------------
  // LOGOUT
  // --------------------------------------------------

  const handleLogout = async () => {
    try {
      await logoutUser();
    } catch (err) {
      console.error("Logout error:", err);
    } finally {
      navigate("/login", { replace: true });
    }
  };

  // --------------------------------------------------
  // SEARCH FILTERS
  // --------------------------------------------------

  const filteredPatients = useMemo(() => {
    const search = searchTerm.toLowerCase().trim();

    if (!search) return stats.allPatients;

    return stats.allPatients.filter((patient) => {
      const name = (
        patient.full_name ||
        patient.name ||
        patient.username ||
        ""
      ).toLowerCase();

      const email = (patient.email || "").toLowerCase();

      return name.includes(search) || email.includes(search);
    });
  }, [stats.allPatients, searchTerm]);

  const filteredPredictions = useMemo(() => {
    const search = searchTerm.toLowerCase().trim();

    if (!search) return stats.allPredictions;

    return stats.allPredictions.filter((prediction) => {
      return (
        String(prediction.id || "").toLowerCase().includes(search) ||
        String(prediction.patient_id || "").toLowerCase().includes(search) ||
        String(prediction.disease || "").toLowerCase().includes(search) ||
        String(prediction.prediction_label || "").toLowerCase().includes(search)
      );
    });
  }, [stats.allPredictions, searchTerm]);

  // --------------------------------------------------
  // ANALYTICS
  // --------------------------------------------------

  const diseaseCounts = useMemo(() => {
    const counts = {};

    stats.allPredictions.forEach((prediction) => {
      const disease = prediction.disease || "Other";
      counts[disease] = (counts[disease] || 0) + 1;
    });

    return counts;
  }, [stats.allPredictions]);

  // --------------------------------------------------
  // COMMON COMPONENTS
  // --------------------------------------------------

  const renderHeader = () => (
    <header className="admin-topbar">
      <div className="admin-topbar-left">
        <button
          className="admin-menu-toggle"
          onClick={() => setSidebarOpen(!sidebarOpen)}
          aria-label="Toggle menu"
        >
          {sidebarOpen ? <X size={22} /> : <Menu size={22} />}
        </button>

        <div>
          <h2>{activeTab}</h2>
          <p>Manage your healthcare prediction system</p>
        </div>
      </div>

      <div className="admin-topbar-right">
        <button
          className="admin-icon-button"
          onClick={handleRefresh}
          title="Refresh dashboard"
          disabled={refreshing}
        >
          <RefreshCw
            size={19}
            className={refreshing ? "admin-spin" : ""}
          />
        </button>

        <button className="admin-icon-button" title="Notifications">
          <Bell size={19} />
        </button>

        <div className="admin-topbar-user">
          <div className="admin-avatar">
            <UserRound size={20} />
          </div>

          <div>
            <strong>{getDisplayName(user)}</strong>
            <span>Administrator</span>
          </div>
        </div>
      </div>
    </header>
  );

  const renderStatCard = (title, value, icon, description) => {
    const Icon = icon;

    return (
      <div className="admin-stat-card" key={title}>
        <div className="admin-stat-card-top">
          <div>
            <p>{title}</p>
            <h2>{value}</h2>
          </div>

          <div className="admin-stat-icon">
            <Icon size={23} />
          </div>
        </div>

        <span>{description}</span>
      </div>
    );
  };

  const renderEmptyState = (message) => (
    <div className="admin-empty-state">
      <Database size={35} />
      <p>{message}</p>
    </div>
  );

  // --------------------------------------------------
  // OVERVIEW
  // --------------------------------------------------

  const renderOverview = () => (
    <>
      <section className="admin-welcome-card">
        <div>
          <span className="admin-welcome-label">
            <ShieldCheck size={16} /> ADMINISTRATOR PANEL
          </span>

          <h1>
            Welcome back, {getDisplayName(user)}!
          </h1>

          <p>
            Monitor patients, disease predictions and healthcare
            analytics from your admin dashboard.
          </p>
        </div>

        <div className="admin-welcome-icon">
          <HeartPulse size={65} />
        </div>
      </section>

      {error && (
        <div className="admin-error-message">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      <section className="admin-stats-grid">
        {renderStatCard(
          "Total Patients",
          stats.patients,
          Users,
          "Registered patient accounts"
        )}

        {renderStatCard(
          "Total Predictions",
          stats.predictions,
          Activity,
          "All recorded predictions"
        )}

        {renderStatCard(
          "Disease Modules",
          stats.diseases,
          HeartPulse,
          "Supported disease categories"
        )}

        {renderStatCard(
          "Recent Records",
          stats.recent.length,
          ClipboardList,
          "Latest five prediction records"
        )}
      </section>

      <div className="admin-content-grid">
        <section className="admin-panel admin-disease-panel">
          <div className="admin-section-heading">
            <div>
              <h3>Supported Disease Modules</h3>
              <p>Available prediction categories</p>
            </div>

            <HeartPulse size={22} />
          </div>

          <div className="admin-disease-list">
            {diseaseModules.map((disease) => {
              const Icon = disease.icon;

              return (
                <div
                  className="admin-disease-item"
                  key={disease.name}
                >
                  <div className="admin-disease-icon">
                    <Icon size={21} />
                  </div>

                  <div>
                    <strong>{disease.name}</strong>
                    <span>{disease.description}</span>
                  </div>

                  <CheckCircle2
                    size={19}
                    className="admin-disease-check"
                  />
                </div>
              );
            })}
          </div>
        </section>

        <section className="admin-panel admin-recent-panel">
          <div className="admin-section-heading">
            <div>
              <h3>Recent Predictions</h3>
              <p>Latest patient prediction records</p>
            </div>

            <button
              className="admin-text-button"
              onClick={() => setActiveTab("Predictions")}
            >
              View All <ChevronRight size={16} />
            </button>
          </div>

          {stats.recent.length === 0 ? (
            renderEmptyState("No prediction records available.")
          ) : (
            <div className="admin-recent-list">
              {stats.recent.map((prediction) => (
                <div
                  className="admin-recent-item"
                  key={prediction.id}
                >
                  <div className="admin-recent-icon">
                    <Activity size={19} />
                  </div>

                  <div className="admin-recent-details">
                    <strong>
                      {prediction.disease || "Disease Prediction"}
                    </strong>

                    <span>
                      Patient ID: {prediction.patient_id ?? "—"}
                    </span>

                    <small>
                      {formatDate(prediction.created_at)}
                    </small>
                  </div>

                  <span className="admin-record-id">
                    #{prediction.id}
                  </span>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </>
  );

  // --------------------------------------------------
  // PATIENTS
  // --------------------------------------------------

  const renderPatients = () => (
    <section className="admin-panel admin-table-panel">
      <div className="admin-section-heading">
        <div>
          <h3>Registered Patients</h3>
          <p>View patient accounts available in the system</p>
        </div>

        <span className="admin-count-badge">
          {stats.allPatients.length} Patients
        </span>
      </div>

      <div className="admin-search-box">
        <Search size={18} />

        <input
          type="text"
          placeholder="Search patients by name or email..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      {stats.allPatients.length === 0 ? (
        renderEmptyState(
          "Patient list API is not available yet. Add the admin users endpoint to display registered patients."
        )
      ) : (
        <div className="admin-table-wrapper">
          <table className="admin-table">
            <thead>
              <tr>
                <th>Patient</th>
                <th>Email</th>
                <th>Role</th>
                <th>Account ID</th>
              </tr>
            </thead>

            <tbody>
              {filteredPatients.map((patient) => (
                <tr key={patient.id}>
                  <td>
                    <div className="admin-table-user">
                      <div className="admin-small-avatar">
                        <UserRound size={17} />
                      </div>

                      <strong>
                        {patient.full_name ||
                          patient.name ||
                          patient.username ||
                          "Patient"}
                      </strong>
                    </div>
                  </td>

                  <td>{patient.email || "—"}</td>

                  <td>
                    <span className="admin-role-badge">
                      {patient.role || "patient"}
                    </span>
                  </td>

                  <td>#{patient.id ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>

          {filteredPatients.length === 0 &&
            renderEmptyState("No matching patients found.")}
        </div>
      )}
    </section>
  );

  // --------------------------------------------------
  // PREDICTIONS
  // --------------------------------------------------

  const renderPredictions = () => (
    <section className="admin-panel admin-table-panel">
      <div className="admin-section-heading">
        <div>
          <h3>All Disease Predictions</h3>
          <p>Prediction records submitted by patients</p>
        </div>

        <span className="admin-count-badge">
          {stats.allPredictions.length} Records
        </span>
      </div>

      <div className="admin-search-box">
        <Search size={18} />

        <input
          type="text"
          placeholder="Search by disease, patient ID or result..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      {stats.allPredictions.length === 0 ? (
        renderEmptyState("No prediction records available.")
      ) : (
        <div className="admin-table-wrapper">
          <table className="admin-table">
            <thead>
              <tr>
                <th>Prediction ID</th>
                <th>Patient ID</th>
                <th>Disease</th>
                <th>Prediction Result</th>
                <th>Model</th>
                <th>Date</th>
              </tr>
            </thead>

            <tbody>
              {filteredPredictions.map((prediction) => (
                <tr key={prediction.id}>
                  <td>#{prediction.id}</td>

                  <td>
                    {prediction.patient_id ?? "—"}
                  </td>

                  <td>
                    <strong>
                      {prediction.disease || "—"}
                    </strong>
                  </td>

                  <td>
                    <span className="admin-result-badge">
                      {prediction.prediction_label || "—"}
                    </span>
                  </td>

                  <td>
                    {prediction.model_name || "—"}
                  </td>

                  <td>
                    {formatDate(prediction.created_at)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {filteredPredictions.length === 0 &&
            renderEmptyState("No matching predictions found.")}
        </div>
      )}
    </section>
  );

  // --------------------------------------------------
  // ANALYTICS
  // --------------------------------------------------

  const renderAnalytics = () => (
    <section className="admin-panel admin-analytics-panel">
      <div className="admin-section-heading">
        <div>
          <h3>Disease Analytics</h3>
          <p>Distribution of recorded disease predictions</p>
        </div>

        <TrendingUp size={23} />
      </div>

      {stats.predictions === 0 ? (
        renderEmptyState("Analytics will appear after predictions are recorded.")
      ) : (
        <div className="admin-analytics-list">
          {diseaseModules.map((disease) => {
            const count =
              Object.entries(diseaseCounts).find(
                ([key]) =>
                  key.toLowerCase() === disease.name.toLowerCase() ||
                  key.toLowerCase().includes(
                    disease.name.replace(" Disease", "").toLowerCase()
                  )
              )?.[1] || 0;

            const percentage = Math.round(
              (count / stats.predictions) * 100
            );

            return (
              <div
                className="admin-analytics-item"
                key={disease.name}
              >
                <div className="admin-analytics-label">
                  <strong>{disease.name}</strong>
                  <span>
                    {count} predictions ({percentage}%)
                  </span>
                </div>

                <div className="admin-progress-track">
                  <div
                    className="admin-progress-fill"
                    style={{ width: `${percentage}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}

      <div className="admin-analytics-summary">
        <div>
          <Activity size={22} />
          <span>Total Predictions</span>
          <strong>{stats.predictions}</strong>
        </div>

        <div>
          <Users size={22} />
          <span>Unique Patients</span>
          <strong>{stats.patients}</strong>
        </div>

        <div>
          <FileText size={22} />
          <span>Disease Modules</span>
          <strong>4</strong>
        </div>
      </div>
    </section>
  );

  // --------------------------------------------------
  // PROFILE
  // --------------------------------------------------

  const renderProfile = () => (
    <section className="admin-panel admin-profile-panel">
      <div className="admin-section-heading">
        <div>
          <h3>Admin Profile</h3>
          <p>Your administrator account information</p>
        </div>

        <ShieldCheck size={24} />
      </div>

      <div className="admin-profile-content">
        <div className="admin-profile-avatar">
          <UserRound size={42} />
        </div>

        <div className="admin-profile-info">
          <h2>{getDisplayName(user)}</h2>
          <span className="admin-role-badge">Administrator</span>
        </div>
      </div>

      <div className="admin-profile-details">
        <div>
          <span>Full Name</span>
          <strong>{getDisplayName(user)}</strong>
        </div>

        <div>
          <span>Email Address</span>
          <strong>{user?.email || "—"}</strong>
        </div>

        <div>
          <span>Account Role</span>
          <strong>{user?.role || "admin"}</strong>
        </div>

        <div>
          <span>Account ID</span>
          <strong>{user?.id ?? "—"}</strong>
        </div>
      </div>
    </section>
  );

  // --------------------------------------------------
  // MAIN CONTENT
  // --------------------------------------------------

  const renderContent = () => {
    switch (activeTab) {
      case "Overview":
        return renderOverview();

      case "Patients":
        return renderPatients();

      case "Predictions":
        return renderPredictions();

      case "Analytics":
        return renderAnalytics();

      case "Profile":
        return renderProfile();

      default:
        return renderOverview();
    }
  };

  // --------------------------------------------------
  // MAIN JSX
  // --------------------------------------------------

  return (
    <div className="admin-dashboard">
      {sidebarOpen && (
        <div
          className="admin-sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <aside
        className={`admin-sidebar ${
          sidebarOpen ? "admin-sidebar-open" : ""
        }`}
      >
        <div className="admin-brand">
          <div className="admin-brand-icon">
            <HeartPulse size={27} />
          </div>

          <div>
            <h2>DigiHealth</h2>
            <span>Admin Portal</span>
          </div>

          <button
            className="admin-sidebar-close"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close sidebar"
          >
            <X size={21} />
          </button>
        </div>

        <div className="admin-sidebar-label">
          MAIN MENU
        </div>

        <nav className="admin-nav">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.name;

            return (
              <button
                key={item.name}
                className={`admin-nav-item ${
                  isActive ? "active" : ""
                }`}
                onClick={() => {
                  setActiveTab(item.name);
                  setSearchTerm("");
                  setSidebarOpen(false);
                }}
              >
                <Icon size={20} />
                <span>{item.name}</span>

                {isActive && (
                  <ChevronRight
                    size={17}
                    className="admin-nav-arrow"
                  />
                )}
              </button>
            );
          })}
        </nav>

        <div className="admin-sidebar-bottom">
          <div className="admin-sidebar-status">
            <div className="admin-status-icon">
              <ShieldCheck size={19} />
            </div>

            <div>
              <strong>System Admin</strong>
              <span>Secure access</span>
            </div>
          </div>

          <button
            className="admin-logout-button"
            onClick={handleLogout}
          >
            <LogOut size={19} />
            <span>Logout</span>
          </button>
        </div>
      </aside>

      <main className="admin-main">
        {renderHeader()}

        <div className="admin-page-content">
          {loading ? (
            <div className="admin-loading">
              <RefreshCw size={30} className="admin-spin" />
              <p>Loading admin dashboard...</p>
            </div>
          ) : (
            renderContent()
          )}
        </div>

        <footer className="admin-footer">
          <span>
            © {new Date().getFullYear()} DigiHealth Disease Prediction System
          </span>

          <span>
            <ShieldCheck size={15} /> Secure Admin Panel
          </span>
        </footer>
      </main>
    </div>
  );
}

export default AdminDashboard;
