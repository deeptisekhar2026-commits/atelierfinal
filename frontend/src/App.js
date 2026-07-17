import React from "react";
import "@/index.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Toaster } from "sonner";
import LoginPage from "./pages/Login";
import TeacherPortal from "./pages/TeacherPortal";
import AdminPanel from "./pages/AdminPanel";

function RequireAuth({ children, adminOnly = false }) {
  const token = localStorage.getItem("atelier_token");
  const role = localStorage.getItem("atelier_role");
  if (!token) return <Navigate to="/" replace />;
  if (adminOnly && role !== "admin") return <Navigate to="/teacher" replace />;
  if (!adminOnly && role === "admin") return <Navigate to="/admin" replace />;
  return children;
}

export default function App() {
  return (
    <BrowserRouter>
      <Toaster
        position="top-right"
        toastOptions={{
          style: {
            background: "#FFFFFF",
            border: "1px solid #E6DCD1",
            color: "#2C2726",
            fontFamily: "Outfit, sans-serif",
          },
        }}
      />
      <Routes>
        <Route path="/" element={<LoginPage />} />
        <Route path="/teacher" element={<RequireAuth><TeacherPortal /></RequireAuth>} />
        <Route path="/admin" element={<RequireAuth adminOnly><AdminPanel /></RequireAuth>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
