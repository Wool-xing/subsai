import { useEffect } from "react";
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from "react-router-dom";
import Layout from "./components/Layout";
import ErrorBoundary from "./components/ErrorBoundary";
import Dashboard from "./pages/Dashboard";
import SubscriptionList from "./pages/SubscriptionList";
import SubscriptionDetail from "./pages/SubscriptionDetail";
import OptimizationCenter from "./pages/OptimizationCenter";
import AlertCenter from "./pages/AlertCenter";
import Settings from "./pages/Settings";
import Login from "./pages/Login";
import PrivacyPolicy from "./pages/PrivacyPolicy";
import TermsOfService from "./pages/TermsOfService";
import NotFound from "./pages/NotFound";

function Private({ children }: { children: React.ReactNode }) {
  const token = localStorage.getItem("access_token");
  return token ? <>{children}</> : <Navigate to="/login" />;
}

function AppRoutes() {
  const nav = useNavigate();
  useEffect(() => {
    const handler = () => nav("/login");
    window.addEventListener("auth:logout", handler);
    return () => window.removeEventListener("auth:logout", handler);
  }, [nav]);

  return (
    <ErrorBoundary>
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/*"
        element={
          <Private>
            <Layout>
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/subscriptions" element={<SubscriptionList />} />
                <Route path="/subscriptions/:id" element={<SubscriptionDetail />} />
                <Route path="/optimize" element={<OptimizationCenter />} />
                <Route path="/alerts" element={<AlertCenter />} />
                <Route path="/settings" element={<Settings />} />
                <Route path="/privacy" element={<PrivacyPolicy />} />
                <Route path="/terms" element={<TermsOfService />} />
                <Route path="*" element={<NotFound />} />
              </Routes>
            </Layout>
          </Private>
        }
      />
    </Routes>
    </ErrorBoundary>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  );
}
