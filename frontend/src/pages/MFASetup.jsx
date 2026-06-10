import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { authAPI } from '../api/axiosConfig';
import { toast } from 'react-toastify';

const MFASetup = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { secret, qrCode } = location.state || {};
  const [code, setCode] = useState('');

  if (!secret) {
    return <div>Invalid state. Go back to settings.</div>;
  }

  const handleVerify = async (e) => {
    e.preventDefault();
    try {
      await authAPI.verifyMFA({ code });
      toast.success('MFA successfully enabled!');
      navigate('/settings');
    } catch (err) {
      toast.error('Invalid code. Try again.');
    }
  };

  return (
    <div style={{ maxWidth: '400px', margin: '0 auto', textAlign: 'center' }}>
      <div className="card">
        <h2>Setup MFA</h2>
        <p style={{ color: 'var(--text-secondary)', margin: '1rem 0' }}>
          Scan the QR code with your authenticator app (e.g. Google Authenticator, Authy).
        </p>
        
        {qrCode && (
          <div style={{ margin: '2rem 0' }}>
            <img src={`data:image/png;base64,${qrCode}`} alt="QR Code" style={{ width: '200px', height: '200px' }} />
          </div>
        )}
        
        <p style={{ fontFamily: 'monospace', marginBottom: '2rem' }}>Secret: {secret}</p>
        
        <form onSubmit={handleVerify}>
          <div className="form-group">
            <input type="text" placeholder="Enter 6-digit code" value={code} onChange={e => setCode(e.target.value)} required />
          </div>
          <button type="submit" className="btn-primary" style={{ width: '100%', marginTop: '1rem' }}>Verify and Enable</button>
        </form>
      </div>
    </div>
  );
};

export default MFASetup;
