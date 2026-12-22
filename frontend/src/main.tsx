import { Suspense } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router";
import Toast from "./Toast";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Website from "./pages/Website";
import Workspace from "./Workspace";
import "./index.css";
createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <Toast />
    <Suspense fallback={<p>Loading workspace…</p>}>
      <Routes>
        {!sessionStorage.getItem("jwt") && (
          <>
            <Route path="/" element={<Website />} />
            <Route path="/index.html" element={<Website />} />
          </>
        )}
        {["features", "pricing", "about", "contact"].map((path) => (
          <Route key={path} path={"/" + path} element={<Website />} />
        ))}
        <Route path="/login" element={<Login />} />
        <Route path="/auth/register" element={<Signup />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="*" element={<Workspace />} />
      </Routes>
    </Suspense>
  </BrowserRouter>,
);
