import React, { useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { authAPI } from '../api/axiosConfig';
import { AuthContext } from '../context/AuthContext';
import './Login.css';

const Login = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [mfaCode, setMfaCode] = useState('');
  const [needsMfa, setNeedsMfa] = useState(false);
  const [tempToken, setTempToken] = useState('');
  
  const { login } = useContext(AuthContext);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const formData = new FormData();
      formData.append('username', username);
      formData.append('password', password);
      
      const res = await authAPI.login(formData);
      
      if (res.data.mfa_required) {
        setNeedsMfa(true);
        setTempToken(res.data.access_token);
        toast.info('MFA required');
      } else {
        login(res.data.user, res.data.access_token);
        toast.success('Login successful');
        navigate('/dashboard');
      }
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Login failed');
    }
  };

  const handleMfaSubmit = async (e) => {
    e.preventDefault();
    try {
      localStorage.setItem('token', tempToken);
      const res = await authAPI.verifyMFA({ code: mfaCode });
      login(res.data.user, res.data.access_token);
      toast.success('Login successful');
      navigate('/dashboard');
    } catch (err) {
      toast.error('Invalid MFA code');
      localStorage.removeItem('token');
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <h2>VulnScanner Login</h2>
        {!needsMfa ? (
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Username</label>
              <input type="text" value={username} onChange={e => setUsername(e.target.value)} required />
            </div>
            <div className="form-group">
              <label>Password</label>
              <input type="password" value={password} onChange={e => setPassword(e.target.value)} required />
            </div>
            <button type="submit" className="submit-btn">Login</button>
          </form>
        ) : (
          <form onSubmit={handleMfaSubmit}>
            <div className="form-group">
              <label>MFA Code</label>
              <input type="text" value={mfaCode} onChange={e => setMfaCode(e.target.value)} required />
            </div>
            <button type="submit" className="submit-btn">Verify MFA</button>
          </form>
        )}
      </div>
    </div>
  );
};

export default Login;
