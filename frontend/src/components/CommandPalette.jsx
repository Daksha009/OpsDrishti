/**
 * Command Palette — Cmd+K / Ctrl+K quick actions overlay.
 * Inspired by Raycast/Linear.
 */

import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import Icon from './Icon';

const COMMANDS = [
  { group: 'Navigation', items: [
    { id: 'dash', label: 'Go to Dashboard', icon: 'dashboard', action: '/', shortcut: 'G D' },
    { id: 'chat', label: 'Open AI Assistant', icon: 'chat', action: '/chat', shortcut: 'G C' },
    { id: 'analyzer', label: 'Failure Analyzer', icon: 'analyzer', action: '/analyzer', shortcut: 'G A' },
    { id: 'gen', label: 'Pipeline Generator', icon: 'generator', action: '/generator', shortcut: 'G G' },
  ]},
  { group: 'Actions', items: [
    { id: 'analyze', label: 'Analyze a Build Log', icon: 'terminal', action: '/analyzer' },
    { id: 'jenkinsfile', label: 'Generate Jenkinsfile', icon: 'file', action: '/generator' },
    { id: 'dockerfile', label: 'Generate Dockerfile', icon: 'docker', action: '/generator' },
  ]},
  { group: 'Quick Questions', items: [
    { id: 'q1', label: 'Why did my build fail?', icon: 'alert', action: '/chat', query: 'Why did my last build fail?' },
    { id: 'q2', label: 'Optimize Docker images', icon: 'layers', action: '/chat', query: 'How do I optimize my Docker image size?' },
    { id: 'q3', label: 'CI/CD best practices', icon: 'zap', action: '/chat', query: 'Best practices for CI/CD on AWS' },
  ]},
];

export default function CommandPalette({ isOpen, onClose }) {
  const [query, setQuery] = useState('');
  const [selectedIdx, setSelectedIdx] = useState(0);
  const inputRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (isOpen) {
      setQuery('');
      setSelectedIdx(0);
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  }, [isOpen]);

  const filtered = COMMANDS.map(group => ({
    ...group,
    items: group.items.filter(item =>
      item.label.toLowerCase().includes(query.toLowerCase())
    ),
  })).filter(g => g.items.length > 0);

  const allItems = filtered.flatMap(g => g.items);

  const handleSelect = (item) => {
    onClose();
    navigate(item.action);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Escape') { onClose(); return; }
    if (e.key === 'ArrowDown') { e.preventDefault(); setSelectedIdx(i => Math.min(i + 1, allItems.length - 1)); }
    if (e.key === 'ArrowUp') { e.preventDefault(); setSelectedIdx(i => Math.max(i - 1, 0)); }
    if (e.key === 'Enter' && allItems[selectedIdx]) { handleSelect(allItems[selectedIdx]); }
  };

  if (!isOpen) return null;

  return (
    <div className="cmd-overlay" onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div className="cmd-palette">
        <div className="cmd-input-wrap">
          <Icon name="analyzer" />
          <input
            ref={inputRef}
            className="cmd-input"
            placeholder="Search commands, pages, actions..."
            value={query}
            onChange={(e) => { setQuery(e.target.value); setSelectedIdx(0); }}
            onKeyDown={handleKeyDown}
          />
        </div>
        <div className="cmd-results">
          {filtered.map((group) => (
            <div key={group.group}>
              <div className="cmd-group-label">{group.group}</div>
              {group.items.map((item) => {
                const globalIdx = allItems.indexOf(item);
                return (
                  <div
                    key={item.id}
                    className={`cmd-item ${globalIdx === selectedIdx ? 'selected' : ''}`}
                    onClick={() => handleSelect(item)}
                    onMouseEnter={() => setSelectedIdx(globalIdx)}
                  >
                    <Icon name={item.icon} />
                    <span>{item.label}</span>
                    {item.shortcut && <span className="cmd-shortcut">{item.shortcut}</span>}
                  </div>
                );
              })}
            </div>
          ))}
          {allItems.length === 0 && (
            <div style={{ padding: '20px', textAlign: 'center', color: 'var(--text-4)', fontSize: '0.82rem' }}>
              No results found
            </div>
          )}
        </div>
        <div className="cmd-footer">
          <span><kbd>Enter</kbd> to select</span>
          <span><kbd>Esc</kbd> to close</span>
        </div>
      </div>
    </div>
  );
}
