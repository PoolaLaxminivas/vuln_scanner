import React, { useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import { authAPI } from '../api/axiosConfig';
import { toast } from 'react-toastify';

const Settings = () => {
  const { user } = useContext(AuthContext);
  const navigate = useNavigate();

  const handleMfaSetup = async () => {
    try {
      const res = await authAPI.setupMFA();
      navigate('/mfa-setup', { state: { secret: res.data.secret, qrCode: res.data.qr_code } });
    } catch (err) {
      toast.error('Failed to initiate MFA setup');
    }
  };

  return (
    <div style={{ maxWidth: '600px' }}>
      <h1>Account Settings</h1>
      
      <div className="card" style={{ marginTop: '1.5rem' }}>
        <h2>Profile</h2>
        <div style={{ marginTop: '1rem', color: 'var(--text-secondary)' }}>
          <p><strong>Username:</strong> {user?.username}</p>
          <p><strong>Email:</strong> {user?.email}</p>
          <p><strong>Role:</strong> <span style={{ textTransform: 'capitalize' }}>{user?.role}</span></p>
        </div>
      </div>
      
      <div className="card" style={{ marginTop: '1.5rem' }}>
        <h2>Security</h2>
        <div style={{ marginTop: '1rem' }}>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem' }}>
            Multi-Factor Authentication (MFA) adds an extra layer of security to your account.
          </p>
          <button className="btn-primary" onClick={handleMfaSetup}>
            {user?.mfa_enabled ? 'Regenerate MFA Secret' : 'Enable MFA'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default Settings;
