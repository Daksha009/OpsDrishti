/**
 * Navbar — with live clock and page title.
 */

import { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';

const pageTitles = {
  '/': 'Dashboard',
  '/chat': 'AI Assistant',
  '/analyzer': 'Jenkins Failure Analyzer',
  '/generator': 'Pipeline Generator',
};

export default function Navbar() {
  const location = useLocation();
  const title = pageTitles[location.pathname] || 'OpsDrishti';
  const [time, setTime] = useState('');

  useEffect(() => {
    const tick = () => {
      const now = new Date();
      setTime(now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false }));
    };
    tick();
    const id = setInterval(tick, 30000);
    return () => clearInterval(id);
  }, []);

  return (
    <header className="navbar">
      <h1 className="navbar-title">{title}</h1>
      <div className="navbar-actions">
        <span className="navbar-time">{time}</span>
      </div>
    </header>
  );
}
