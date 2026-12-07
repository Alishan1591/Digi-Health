
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Activity, Eye, EyeOff, Lock, Mail, ShieldCheck,
  HeartPulse, BrainCircuit, ArrowRight, Sparkles
} from "lucide-react";
import { loginUser } from "../services/api";
import "./Auth.css";

export default function Login() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    email: "",
    password: "",
  });

  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (!form.email || !form.password) {
      setError("Please enter email and password.");
      return;
    }

    try {
      setLoading(true);

      const data = await loginUser(form);

      localStorage.setItem("access_token", data.access_token);
      localStorage.setItem("user", JSON.stringify(data.user));

      if (data.user.role === "admin") {
        navigate("/admin/dashboard");
      } else {
        navigate("/patient/dashboard");
      }
    } catch (err) {
      setError(
        err.response?.data?.detail || "Login failed. Check your credentials."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="auth-page">
      <section className="auth-shell">

        <div className="auth-visual">
          <div className="auth-logo">
            <div className="auth-logo-icon"><Activity size={27} /></div>
            <div>
              <h1>Digi<span>Health</span></h1>
              <p>Intelligent Healthcare</p>
            </div>
          </div>

          <div className="auth-hero">
            <div className="auth-pill">
              <Sparkles size={14} /> Smarter Healthcare
            </div>

            <h2>
              Your Health.<br />
              Our <span>Intelligence.</span>
            </h2>

            <p>
              Explore AI-powered disease prediction with explainable
              insights that help you understand your health data.
            </p>

            <div className="auth-feature-list">
              <div className="auth-feature">
                <div className="auth-feature-icon"><BrainCircuit size={19} /></div>
                AI-powered disease prediction
              </div>
              <div className="auth-feature">
                <div className="auth-feature-icon"><Activity size={19} /></div>
                Explainable AI insights
              </div>
              <div className="auth-feature">
                <div className="auth-feature-icon"><ShieldCheck size={19} /></div>
                Secure personal dashboard
              </div>
            </div>
          </div>

          <div className="auth-visual-footer">
            © 2026 DigiHealth · Intelligent Healthcare Prediction System
          </div>
        </div>

        <div className="auth-form-panel">
          <div className="auth-form-content">

            <div className="auth-mobile-logo">
              <div className="auth-logo-icon"><Activity size={24} /></div>
              <div className="auth-logo">
                <h1>Digi<span>Health</span></h1>
              </div>
            </div>

            <div className="auth-heading">
              <span className="auth-eyebrow">WELCOME BACK</span>
              <h2>Sign in to DigiHealth</h2>
              <p>Enter your credentials to access your dashboard.</p>
            </div>

            {error && <div className="auth-error">{error}</div>}

            <form onSubmit={handleSubmit}>
              <label htmlFor="login-email">Email Address</label>
              <div className="auth-input">
                <Mail size={18} />
                <input
                  id="login-email"
                  type="email"
                  name="email"
                  placeholder="name@example.com"
                  value={form.email}
                  onChange={handleChange}
                  autoComplete="email"
                  required
                />
              </div>

              <label htmlFor="login-password">Password</label>
              <div className="auth-input">
                <Lock size={18} />
                <input
                  id="login-password"
                  type={showPassword ? "text" : "password"}
                  name="password"
                  placeholder="Enter your password"
                  value={form.password}
                  onChange={handleChange}
                  autoComplete="current-password"
                  required
                />
                <button
                  type="button"
                  className="password-toggle"
                  onClick={() => setShowPassword(!showPassword)}
                  aria-label="Toggle password visibility"
                >
                  {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>

              <button className="auth-submit" type="submit" disabled={loading}>
                {loading ? "Signing in..." : "Sign In"}
                {!loading && <ArrowRight size={17} />}
              </button>
            </form>

            <div className="auth-footer">
              Don't have an account?
              <Link to="/register">Create Account</Link>
            </div>

            <div className="auth-trust">
              <ShieldCheck size={14} />
              Protected account access
            </div>

            <p className="auth-disclaimer">
              AI-based predictions are for research and decision support only.
              They are not a medical diagnosis.
            </p>
          </div>
        </div>

      </section>
    </main>
  );
}
