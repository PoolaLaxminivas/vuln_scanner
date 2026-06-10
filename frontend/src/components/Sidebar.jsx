import React, { useContext, useState } from 'react';
import { NavLink } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import './Sidebar.css';

const Sidebar = () => {
  const { user, hasRole } = useContext(AuthContext);
  const [collapsed, setCollapsed] = useState(false);

  const menuItems = [
    { path: '/dashboard', label: 'Dashboard', icon: '📊', roles: [] },
    { path: '/assets', label: 'Assets', icon: '💻', roles: ['admin', 'security_analyst', 'soc_engineer'] },
    { path: '/scans', label: 'Scans', icon: '🔍', roles: ['admin', 'security_analyst', 'soc_engineer'] },
    { path: '/vulnerabilities', label: 'Vulnerabilities', icon: '⚠️', roles: [] },
    { path: '/security-tests', label: 'Security Tests', icon: '🛡️', roles: ['admin', 'security_analyst'] },
    { path: '/risk', label: 'Risk Assessment', icon: '📈', roles: [] },
    { path: '/reports', label: 'Reports', icon: '📄', roles: [] },
    { path: '/remediation', label: 'Remediation', icon: '🔧', roles: ['admin', 'security_analyst', 'soc_engineer'] },
    { path: '/audit-logs', label: 'Audit Logs', icon: '📋', roles: ['admin', 'auditor'] },
    { path: '/admin', label: 'Admin Panel', icon: '⚙️', roles: ['admin'] },
  ];

  if (!user) return null;

  return (
    <>
      <div style={{ width: collapsed ? '60px' : '240px', transition: 'width 0.3s', flexShrink: 0 }}></div>
      <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
        <div className="sidebar-header">
          <h2 className="logo">{collapsed ? 'VS' : 'VulnScanner'}</h2>
          <button className="toggle-btn" onClick={() => setCollapsed(!collapsed)}>
            {collapsed ? '▶' : '◀'}
          </button>
        </div>
        <nav className="sidebar-nav">
          {menuItems.map(item => {
            if (item.roles.length > 0 && !hasRole(...item.roles)) {
              return null;
            }
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
                title={collapsed ? item.label : ''}
              >
                <span className="icon">{item.icon}</span>
                {!collapsed && <span className="label">{item.label}</span>}
              </NavLink>
            );
          })}
        </nav>
      </aside>
    </>
  );
};

export default Sidebar;
