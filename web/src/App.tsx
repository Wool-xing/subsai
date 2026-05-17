import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout";
import ErrorBoundary from "./components/ErrorBoundary";
import Dashboard from "./pages/Dashboard";
import SubscriptionList from "./pages/SubscriptionList";
import SubscriptionDetail from "./pages/SubscriptionDetail";
import OptimizationCenter from "./pages/OptimizationCenter";
import AlertCenter from "./pages/AlertCenter";
import Settings from "./pages/Settings";
import Login from "./pages/Login";
import NotFound from "./pages/NotFound";

function Private({ children }: { children: React.ReactNode }) {
  const token = localStorage.getItem("access_token");
  return token ? <>{children}</> : <Navigate to="/login" />;
}

export default function App() {
  return (
    <BrowserRouter>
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
                  <Route path="*" element={<NotFound />} />
                </Routes>
              </Layout>
            </Private>
          }
        />
      </Routes>
      </ErrorBoundary>
    </BrowserRouter>
  );
}
