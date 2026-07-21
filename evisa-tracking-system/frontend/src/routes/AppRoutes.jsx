import { Routes, Route } from "react-router-dom";
import Layout from "../components/Layout.jsx";
import ProtectedRoute from "../components/ProtectedRoute.jsx";
import AdminApplicationDetail from "../pages/AdminApplicationDetail.jsx";
import AdminDashboard from "../pages/AdminDashboard.jsx";
import DocumentUpload from "../pages/DocumentUpload.jsx";
import EntryExitHistory from "../pages/EntryExitHistory.jsx";
import Home from "../pages/Home.jsx";
import Login from "../pages/Login.jsx";
import Notifications from "../pages/Notifications.jsx";
import OfficerDashboard from "../pages/OfficerDashboard.jsx";
import Register from "../pages/Register.jsx";
import TravellerDashboard from "../pages/TravellerDashboard.jsx";
import VisaApplication from "../pages/VisaApplication.jsx";

const travellerRoute = (element) => (
  <ProtectedRoute allowedRoles={["traveller"]}>{element}</ProtectedRoute>
);

const adminRoute = (element) => (
  <ProtectedRoute allowedRoles={["admin"]}>{element}</ProtectedRoute>
);

const officerRoute = (element) => (
  <ProtectedRoute allowedRoles={["officer"]}>{element}</ProtectedRoute>
);

export default function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="login" element={<Login />} />
        <Route path="register" element={<Register />} />

        <Route path="traveller/dashboard" element={travellerRoute(<TravellerDashboard />)} />
        <Route path="traveller/apply" element={travellerRoute(<VisaApplication />)} />
        <Route path="traveller/documents" element={travellerRoute(<DocumentUpload />)} />
        <Route path="traveller/history" element={travellerRoute(<EntryExitHistory />)} />
        <Route path="traveller/notifications" element={travellerRoute(<Notifications />)} />

        <Route path="admin/dashboard" element={adminRoute(<AdminDashboard />)} />
        <Route
          path="admin/applications/:applicationId"
          element={adminRoute(<AdminApplicationDetail />)}
        />
        <Route path="officer/verify" element={officerRoute(<OfficerDashboard />)} />
        <Route path="officer/dashboard" element={officerRoute(<OfficerDashboard />)} />
        <Route path="officer/history" element={officerRoute(<EntryExitHistory />)} />
      </Route>
    </Routes>
  );
}
