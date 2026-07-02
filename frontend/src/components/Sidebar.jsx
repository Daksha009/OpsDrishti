/**
 * Sidebar — live system status from /api/jenkins/status, polling every 30s.
 */

import { useState, useEffect } from 'react';
import { NavLink } from 'react-router-dom';
import Icon from './Icon';
import { getSystemStatus } from '../utils/api';

const navItems = [
  { section: 'Main', items: [
    { to: '/', icon: 'dashboard', label: 'Dashboard' },
    { to: '/chat', icon: 'chat', label: 'AI Assistant' },
  ]},
  { section: 'Tools', items: [
    { to: '/analyzer', icon: 'analyzer', label: 'Failure Analyzer' },
    { to: '/generator', icon: 'generator', label: 'Generator' },
  ]},
];

export default function Sidebar({ onOpenCmdPalette }) {
  const [services, setServices] = useState([
    { name: 'Jenkins', status: 'offline', detail: 'Checking...' },
    { name: 'Docker', status: 'offline', detail: 'Checking...' },
    { name: 'API', status: 'online', detail: 'Healthy' },
  ]);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const res = await getSystemStatus();
        setServices(res.data.services);
      } catch {
        // API itself is down
        setServices([
          { name: 'Jenkins', status: 'offline', detail: 'Unavailable' },
          { name: 'Docker', status: 'offline', detail: 'Unavailable' },
          { name: 'API', status: 'offline', detail: 'Disconnected' },
        ]);
      }
    };
    fetchStatus();
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="sidebar-logo"><Icon name="zap" /></div>
        <div>
          <div className="sidebar-title">OpsDrishti</div>
          <div className="sidebar-subtitle">CI/CD Observability</div>
        </div>
      </div>

      <div className="sidebar-search" onClick={onOpenCmdPalette} role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && onOpenCmdPalette?.()}>
        <Icon name="analyzer" />
        <span>Search...</span>
        <span className="sidebar-search-key">Ctrl K</span>
      </div>

      <nav className="sidebar-nav">
        {navItems.map((section) => (
          <div key={section.section}>
            <div className="sidebar-section-label">{section.section}</div>
            {section.items.map((item) => (
              <NavLink key={item.to} to={item.to}
                className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
                end={item.to === '/'}>
                <span className="nav-icon"><Icon name={item.icon} /></span>
                <span className="nav-label">{item.label}</span>
              </NavLink>
            ))}
          </div>
        ))}
      </nav>

      <div className="sidebar-status">
        {services.map((svc) => (
          <div className="status-row" key={svc.name}>
            <span><span className={`status-dot ${svc.status}`} />{svc.name}</span>
            <span>{svc.detail}</span>
          </div>
        ))}
      </div>

      <div className="sidebar-footer">
        <span className="version-dot" />
        v1.0.0
      </div>
    </aside>
  );
}
