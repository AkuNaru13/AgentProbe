import { lazy, useEffect, useState } from "react";
import { Navigate } from "react-router";
import { api } from "./session";
const App = lazy(() => import("./App"));
export default function Workspace() {
  const [email, set] = useState(""),
    [error, fail] = useState(false);
  useEffect(() => {
    if (sessionStorage.getItem("jwt"))
      api("/auth/me")
        .then((u) => set(u.email))
        .catch(() => fail(true));
  }, []);
  if (!sessionStorage.getItem("jwt")) return <Navigate to="/login" replace />;
  if (error)
    return (
      <p role="alert">
        Workspace unavailable. <a href="/login">Log in again</a>
      </p>
    );
  return email ? <App email={email} /> : <p>Checking session…</p>;
}
