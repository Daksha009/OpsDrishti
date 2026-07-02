/**
 * Code block with syntax highlighting and copy button.
 */

import { useState } from 'react';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism';

export default function CodeBlock({ code, language = 'groovy', showHeader = true }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  return (
    <div className="code-block">
      {showHeader && (
        <div className="code-block-header">
          <span className="code-block-lang">{language}</span>
          <button
            className={`code-block-copy ${copied ? 'copied' : ''}`}
            onClick={handleCopy}
          >
            {copied ? '✓ Copied' : '📋 Copy'}
          </button>
        </div>
      )}
      <SyntaxHighlighter
        language={language}
        style={oneDark}
        customStyle={{
          margin: 0,
          padding: '16px',
          background: 'rgba(0, 0, 0, 0.3)',
          fontSize: '0.82rem',
          borderRadius: showHeader ? '0' : 'var(--radius-md)',
        }}
      >
        {code}
      </SyntaxHighlighter>
    </div>
  );
}
