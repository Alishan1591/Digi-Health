
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Activity, User, Mail, Phone, Lock, Eye, EyeOff,
  ShieldCheck, BrainCircuit, HeartPulse, ArrowRight, Sparkles
} from "lucide-react";
import { registerUser } from "../services/api";
import "./Auth.css";

export default function Register() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    password: "",
  });

  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    if (form.password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    if (form.password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    try {
      setLoading(true);

      await registerUser({
        ...form,
        phone: form.phone.trim() || null,
      });

      setSuccess("Account created successfully! Redirecting to login...");

      setTimeout(() => navigate("/login"), 1500);
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(
        typeof detail === "string"
          ? detail
          : "Registration failed. Please check your details."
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
              <Sparkles size={14} /> Join DigiHealth
            </div>

            <h2>
              Take a Smarter<br />
              Step Towards <span>Health.</span>
            </h2>

            <p>
              Create your account to explore AI-powered disease prediction,
              understand health indicators and access your prediction history.
            </p>

            <div className="auth-feature-list">
              <div className="auth-feature">
                <div className="auth-feature-icon"><BrainCircuit size={19} /></div>
                Intelligent prediction tools
              </div>
              <div className="auth-feature">
                <div className="auth-feature-icon"><HeartPulse size={19} /></div>
                Multiple disease assessments
              </div>
              <div className="auth-feature">
                <div className="auth-feature-icon"><ShieldCheck size={19} /></div>
                Personal account dashboard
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
              <span className="auth-eyebrow">GET STARTED</span>
              <h2>Create your account</h2>
              <p>Fill in your details to join the DigiHealth platform.</p>
            </div>

            {error && <div className="auth-error">{error}</div>}
            {success && <div className="auth-success">{success}</div>}

            <form onSubmit={handleSubmit}>
              <div className="auth-register-grid">

                <div className="auth-field full-width">
                  <label htmlFor="register-name">Full Name</label>
                  <div className="auth-input">
                    <User size={17} />
                    <input
                      id="register-name"
                      name="full_name"
                      placeholder="Enter your full name"
                      value={form.full_name}
                      onChange={handleChange}
                      minLength={2}
                      maxLength={120}
                      autoComplete="name"
                      required
                    />
                  </div>
                </div>

                <div className="auth-field full-width">
                  <label htmlFor="register-email">Email Address</label>
                  <div className="auth-input">
                    <Mail size={17} />
                    <input
                      id="register-email"
                      type="email"
                      name="email"
                      placeholder="name@example.com"
                      value={form.email}
                      onChange={handleChange}
                      autoComplete="email"
                      required
                    />
                  </div>
                </div>

                <div className="auth-field full-width">
                  <label htmlFor="register-phone">Phone Number <span style={{color:"#898087"}}>(Optional)</span></label>
                  <div className="auth-input">
                    <Phone size={17} />
                    <input
                      id="register-phone"
                      type="tel"
                      name="phone"
                      placeholder="Enter your phone number"
                      value={form.phone}
                      onChange={handleChange}
                      maxLength={20}
                      autoComplete="tel"
                    />
                  </div>
                </div>

                <div className="auth-field">
                  <label htmlFor="register-password">Password</label>
                  <div className="auth-input">
                    <Lock size={17} />
                    <input
                      id="register-password"
                      type={showPassword ? "text" : "password"}
                      name="password"
                      placeholder="Minimum 8 characters"
                      value={form.password}
                      onChange={handleChange}
                      minLength={8}
                      maxLength={72}
                      autoComplete="new-password"
                      required
                    />
                    <button
                      type="button"
                      className="password-toggle"
                      onClick={() => setShowPassword(!showPassword)}
                      aria-label="Toggle password visibility"
                    >
                      {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
                    </button>
                  </div>
                </div>

                <div className="auth-field">
                  <label htmlFor="register-confirm">Confirm Password</label>
                  <div className="auth-input">
                    <Lock size={17} />
                    <input
                      id="register-confirm"
                      type={showConfirmPassword ? "text" : "password"}
                      placeholder="Re-enter password"
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      autoComplete="new-password"
                      required
                    />
                    <button
                      type="button"
                      className="password-toggle"
                      onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                      aria-label="Toggle confirm password visibility"
                    >
                      {showConfirmPassword ? <EyeOff size={17} /> : <Eye size={17} />}
                    </button>
                  </div>
                </div>

              </div>

              <p className="auth-password-hint">
                Use at least 8 characters for your password.
              </p>

              <button className="auth-submit" type="submit" disabled={loading}>
                {loading ? "Creating Account..." : "Create Account"}
                {!loading && <ArrowRight size={17} />}
              </button>
            </form>

            <div className="auth-footer">
              Already have an account?
              <Link to="/login">Sign In</Link>
            </div>

            <div className="auth-trust">
              <ShieldCheck size={14} />
              Your account is protected by authentication controls
            </div>

            <p className="auth-disclaimer">
              Your information is used to provide access to your DigiHealth account.
              Predictions are not a substitute for professional medical advice.
            </p>
          </div>
        </div>

      </section>
    </main>
  );
}
