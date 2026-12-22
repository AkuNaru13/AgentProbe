import { Suspense } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Workspace from "./Workspace";
import "./index.css";
createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <Suspense fallback={<p>Loading workspace…</p>}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="*" element={<Workspace />} />
      </Routes>
    </Suspense>
  </BrowserRouter>,
);
