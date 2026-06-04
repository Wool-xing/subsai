import { useEffect, lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route, Navigate, useNavigate } from "react-router-dom";
import Layout from "./components/Layout";
import ErrorBoundary from "./components/ErrorBoundary";

// Eager: login, not-found (always needed)
import Login from "./pages/Login";
import NotFound from "./pages/NotFound";

// Lazy: heavy pages with charts, lists, etc.
const Dashboard = lazy(() => import("./pages/Dashboard"));
const SubscriptionList = lazy(() => import("./pages/SubscriptionList"));
const SubscriptionDetail = lazy(() => import("./pages/SubscriptionDetail"));
const OptimizationCenter = lazy(() => import("./pages/OptimizationCenter"));
const AlertCenter = lazy(() => import("./pages/AlertCenter"));
const Settings = lazy(() => import("./pages/Settings"));
const PrivacyPolicy = lazy(() => import("./pages/PrivacyPolicy"));
const TermsOfService = lazy(() => import("./pages/TermsOfService"));
const Income = lazy(() => import("./pages/Income"));
const Insurance = lazy(() => import("./pages/Insurance"));
const TaxPage = lazy(() => import("./pages/Tax"));

function PageLoader() {
  return (
    <div className="flex items-center justify-center min-h-[40vh]">
      <div className="animate-pulse text-gray-400 text-sm">Loading...</div>
    </div>
  );
}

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
              <Suspense fallback={<PageLoader />}>
                <Routes>
                  <Route path="/" element={<Dashboard />} />
                  <Route path="/subscriptions" element={<SubscriptionList />} />
                  <Route path="/subscriptions/:id" element={<SubscriptionDetail />} />
                  <Route path="/optimize" element={<OptimizationCenter />} />
                  <Route path="/alerts" element={<AlertCenter />} />
                  <Route path="/settings" element={<Settings />} />
                  <Route path="/income" element={<Income />} />
                  <Route path="/insurance" element={<Insurance />} />
                  <Route path="/tax" element={<TaxPage />} />
                  <Route path="/privacy" element={<PrivacyPolicy />} />
                  <Route path="/terms" element={<TermsOfService />} />
                  <Route path="*" element={<NotFound />} />
                </Routes>
              </Suspense>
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
