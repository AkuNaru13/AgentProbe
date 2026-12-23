import { Suspense } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router";
import Toast from "./Toast";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Workspace from "./Workspace";
import "./index.css";
createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <Toast />
    <Suspense fallback={<p>Loading workspace...</p>}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/auth/register" element={<Signup />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="*" element={<Workspace />} />
      </Routes>
    </Suspense>
  </BrowserRouter>,
);
