import { useState } from "react";
import ThemeToggle from "../ThemeToggle";
import Navbar from "./Navbar";
import logo from "../assets/logo/agentprobe.svg";
import { forget } from "../session";
export default function Login({ signup = false }) {
  const [show, toggle] = useState(false),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const label = signup ? "Sign up" : "Log in";
  return (
    <main className="page-enter max-w-md mx-auto px-4 py-10 space-y-6">
      <div className="flex items-center gap-3">
        <a href="/" aria-label="Home" className="shrink-0">
          <img src={logo} width="38" height="38" alt="AgentProbe" />
        </a>
        <div className="ml-auto">
          <Navbar />
        </div>
        <ThemeToggle />
      </div>
      <form
        className="panel pad grid gap-5 animate-fade-in"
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
              setError(result.detail);
              return;
            }
            forget();
            sessionStorage.setItem("apiKey", key);
            sessionStorage.setItem("jwt", result.access_token);
            location.replace("/dashboard");
          } catch {
            setError(
              "Couldn’t connect. Check that the API is running and your browser allows session storage.",
            );
          } finally {
            setBusy(false);
          }
        }}
      >
        <div>
          <h1>{signup ? "Create a local account" : "Log in to AgentProbe"}</h1>
          <p className="text-slate-600 mt-2">
            {signup
              ? "Your account and saved traces live on this machine."
              : "Use the email and password you set up on this machine."}
          </p>
        </div>
        <label htmlFor="email">
          Email
          <input
            className="input"
            id="email"
            type="email"
            name="email"
            autoComplete="username"
            required
          />
        </label>
        <label htmlFor="password">
          Password
          <input
            className="input"
            id="password"
            name="password"
            type={show ? "text" : "password"}
            autoComplete={signup ? "new-password" : "current-password"}
            required
            minLength={signup ? 8 : undefined}
          />
        </label>
        <div className="flex flex-wrap gap-3 items-center">
          <button
            aria-label={show ? "Hide password" : "Show password"}
            className="btn btn-sm"
            type="button"
            aria-pressed={show}
            onClick={() => toggle(!show)}
          >
            {show ? "Hide" : "Show"} password
          </button>
          {signup && (
            <small>
              Use at least 8 characters with no spaces. The limit is 72 bytes.
            </small>
          )}
        </div>
        <details>
          <summary className="cursor-pointer">Custom API key</summary>
          <p className="text-sm text-slate-600 my-2">
            Only fill this in if you changed API_TOKEN on the server.
          </p>
          <label htmlFor="key">
            API key
            <input
              id="key"
              type="password"
              className="input"
              name="key"
              autoComplete="off"
              placeholder="Default development key"
            />
          </label>
        </details>
        {error && (
          <p role="alert" className="fail p-3">
            {error}
          </p>
        )}
        <button aria-label={label} className="btn btn-primary" disabled={busy}>
          {label}
        </button>
      </form>
    </main>
  );
}
