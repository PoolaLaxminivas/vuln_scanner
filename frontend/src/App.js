import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ToastContainer } from 'react-toastify';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Sidebar from './components/Sidebar';
import Navbar from './components/Navbar';

import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Assets from './pages/Assets';
import Scans from './pages/Scans';

import Register from './pages/Register';
import AssetDetail from './pages/AssetDetail';
import ScanDetail from './pages/ScanDetail';
import Vulnerabilities from './pages/Vulnerabilities';
import VulnerabilityDetail from './pages/VulnerabilityDetail';
import RiskAssessment from './pages/RiskAssessment';
import Reports from './pages/Reports';
import Remediation from './pages/Remediation';
import AuditLogs from './pages/AuditLogs';
import Settings from './pages/Settings';
import MFASetup from './pages/MFASetup';
import AdminPanel from './pages/AdminPanel';
import Unauthorized from './pages/Unauthorized';

const Layout = ({ children }) => {
  return (
    <div style={{ display: 'flex' }}>
      <Sidebar />
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        <Navbar />
        <main style={{ padding: '20px', animation: 'fadeIn 0.3s' }}>
          {children}
        </main>
      </div>
    </div>
  );
};

function App() {
  return (
    <AuthProvider>
      <Router>
        <ToastContainer theme="dark" />
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/unauthorized" element={<Unauthorized />} />
          
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          
          {/* Protected Routes */}
          <Route path="/dashboard" element={<ProtectedRoute><Layout><Dashboard /></Layout></ProtectedRoute>} />
          <Route path="/assets" element={<ProtectedRoute allowedRoles={['admin', 'security_analyst', 'soc_engineer']}><Layout><Assets /></Layout></ProtectedRoute>} />
          <Route path="/assets/:id" element={<ProtectedRoute allowedRoles={['admin', 'security_analyst', 'soc_engineer']}><Layout><AssetDetail /></Layout></ProtectedRoute>} />
          <Route path="/scans" element={<ProtectedRoute allowedRoles={['admin', 'security_analyst', 'soc_engineer']}><Layout><Scans /></Layout></ProtectedRoute>} />
          <Route path="/scans/:id" element={<ProtectedRoute allowedRoles={['admin', 'security_analyst', 'soc_engineer']}><Layout><ScanDetail /></Layout></ProtectedRoute>} />
          <Route path="/vulnerabilities" element={<ProtectedRoute><Layout><Vulnerabilities /></Layout></ProtectedRoute>} />
          <Route path="/vulnerabilities/:id" element={<ProtectedRoute><Layout><VulnerabilityDetail /></Layout></ProtectedRoute>} />
          <Route path="/security-tests" element={<ProtectedRoute allowedRoles={['admin', 'security_analyst']}><Layout><div>Security Tests Placeholder</div></Layout></ProtectedRoute>} />
          <Route path="/risk" element={<ProtectedRoute><Layout><RiskAssessment /></Layout></ProtectedRoute>} />
          <Route path="/reports" element={<ProtectedRoute><Layout><Reports /></Layout></ProtectedRoute>} />
          <Route path="/remediation" element={<ProtectedRoute allowedRoles={['admin', 'security_analyst', 'soc_engineer']}><Layout><Remediation /></Layout></ProtectedRoute>} />
          <Route path="/audit-logs" element={<ProtectedRoute allowedRoles={['admin', 'auditor']}><Layout><AuditLogs /></Layout></ProtectedRoute>} />
          <Route path="/settings" element={<ProtectedRoute><Layout><Settings /></Layout></ProtectedRoute>} />
          <Route path="/mfa-setup" element={<ProtectedRoute><Layout><MFASetup /></Layout></ProtectedRoute>} />
          <Route path="/admin" element={<ProtectedRoute allowedRoles={['admin']}><Layout><AdminPanel /></Layout></ProtectedRoute>} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
