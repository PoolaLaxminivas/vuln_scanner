import React, { useContext } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import './Navbar.css';

const Navbar = () => {
  const { user, logout } = useContext(AuthContext);
  const navigate = useNavigate();

  return (
    <header className="navbar">
      <div className="navbar-search">
        <input type="text" placeholder="Search..." />
      </div>
      <div className="navbar-actions">
        {user ? (
          <>
            <span className="user-info">
              {user.username} ({user.role})
            </span>
            <Link to="/settings" className="nav-btn">⚙️</Link>
            <button className="logout-btn" onClick={logout}>Logout</button>
          </>
        ) : (
          <button className="login-btn" onClick={() => navigate('/login')}>Login</button>
        )}
      </div>
    </header>
  );
};

export default Navbar;
