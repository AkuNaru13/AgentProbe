import TraceWave from "../TraceWave";
import { useState } from "react";
import ThemeToggle from "../ThemeToggle";
import {
  ArrowRight,
  Eye,
  EyeOff,
  KeyRound,
  LockKeyhole,
  Mail,
  Monitor,
  ChevronRight,
} from "lucide-react";
import "./auth.css";
import logo from "../assets/logo/tracevouch.svg";
import { forget } from "../session";
export default function Login({ signup = false }) {
  const [show, toggle] = useState(false),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const label = signup ? "Sign up" : "Log in";
  const Visibility = show ? EyeOff : Eye;
  return (
    <main className="auth-shell">
      <a className="auth-brand" href="/" aria-label="Home">
        <img src={logo} width="38" height="38" alt="" />
        TraceVouch
      </a>
      <div className="auth-art" aria-hidden="true">
        <div className="auth-story">
          <p>
            Trace every step.
            <br />
            <span>Catch regressions.</span>
          </p>
          <div>
            See which tools your agent called and where a run went off course.
          </div>
        </div>
        <TraceWave />
        <div className="auth-local">
          <Monitor size={17} /> Your traces stay on this machine
        </div>
      </div>
      <nav aria-label="Site" className="auth-links">
        <a href="/about">About</a>
        <a href="/contact">Contact</a>
        <ThemeToggle />
      </nav>
      <form
        key={label}
        className="auth-form"
        onSubmit={async (e) => {
          e.preventDefault();
          const data = new FormData(e.currentTarget);
          setBusy(true);
          setError("");
          try {
            const key = String(data.get("key") || "dev-secret-token");
            const r = await fetch(
              "/api/auth/" + (signup ? "register" : "login"),
              {
                method: "POST",
                redirect: "error",
                headers: {
                  "X-API-KEY": key,
                  "Content-Type": "application/json",
                },
                body: JSON.stringify({
                  email: data.get("email"),
                  password: data.get("password"),
                }),
              },
            );
            const result = await r.json();
            if (!r.ok) {
              setError(
                typeof result.detail === "string"
                  ? result.detail
                  : "Check your email and password and try again.",
              );
              return;
            }
            forget();
            sessionStorage.setItem("apiKey", key);
            sessionStorage.setItem("jwt", result.access_token);
            location.replace("/dashboard");
          } catch {
            setError(
              "Couldnâ€™t connect. Check that the API is running and your browser allows session storage.",
            );
          } finally {
            setBusy(false);
          }
        }}
      >
        <div>
          <h1>{signup ? "Create your account" : "Welcome back"}</h1>
          <p>
            {signup
              ? "Set up a local workspace for your agent tests."
              : "Log in to your local TraceVouch workspace."}
          </p>
        </div>
        <div>
          <label htmlFor="email">Email</label>
          <div className="auth-field">
            <Mail size={18} aria-hidden="true" />
            <input
              id="email"
              type="email"
              name="email"
              autoComplete="username"
              placeholder="you@example.com"
              required
            />
          </div>
        </div>
        <div>
          <label htmlFor="password">Password</label>
          <div className="auth-field">
            <LockKeyhole size={18} aria-hidden="true" />
            <input
              id="password"
              name="password"
              type={show ? "text" : "password"}
              autoComplete={signup ? "new-password" : "current-password"}
              placeholder={signup ? "Create a password" : "Enter your password"}
              required
              minLength={signup ? 8 : undefined}
              aria-describedby={signup ? "password-help" : undefined}
            />
            <button
              type="button"
              aria-label={show ? "Hide password" : "Show password"}
              aria-pressed={show}
              onClick={() => toggle(!show)}
            >
              <Visibility size={19} aria-hidden="true" />
            </button>
          </div>
          {signup && (
            <p id="password-help">
              Use at least 8 characters, no spaces and up to 72 bytes.
            </p>
          )}
        </div>
        <details>
          <summary>
            <KeyRound size={16} />
            Custom API key
            <ChevronRight size={15} />
          </summary>
          <p>Only needed if you changed API_TOKEN on the server.</p>
          <label htmlFor="key">API key</label>
          <div className="auth-field">
            <KeyRound size={18} aria-hidden="true" />
            <input
              id="key"
              type="password"
              name="key"
              autoComplete="off"
              placeholder="Default development key"
            />
          </div>
        </details>
        {error && (
          <p role="alert" className="fail">
            {error}
          </p>
        )}
        <button aria-label={label} className="auth-submit" disabled={busy}>
          {busy ? (signup ? "Creating account…" : "Logging in…") : label}
          <ArrowRight size={18} />
        </button>
        <p className="auth-switch">
          {signup ? "Already have an account?" : "New to TraceVouch?"}{" "}
          <a href={signup ? "/login" : "/signup"}>
            {signup ? "Log in" : "Sign up"}
          </a>
        </p>
      </form>
    </main>
  );
}
