/**
 * Chat — clean, no emojis. Uses SVG icons for avatars.
 */

import { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import CodeBlock from '../../components/CodeBlock';
import Icon from '../../components/Icon';
import { streamMessage } from '../../utils/api';

const SUGGESTIONS = [
  "Why did my last build fail?",
  "Generate a Jenkinsfile for Node.js",
  "How to optimize Docker image size?",
  "Explain Jenkins shared libraries",
  "Best practices for CI/CD on AWS",
  "ECS vs EKS — which to choose?",
];

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (text = input) => {
    if (!text.trim() || isStreaming) return;

    setMessages(prev => [...prev, { role: 'user', content: text.trim() }]);
    setInput('');
    setIsStreaming(true);
    setMessages(prev => [...prev, { role: 'assistant', content: '' }]);

    let fullResponse = '';

    await streamMessage(
      text.trim(),
      sessionId,
      (chunk, newSessionId) => {
        if (newSessionId) { setSessionId(newSessionId); return; }
        fullResponse += chunk;
        setMessages(prev => {
          const updated = [...prev];
          updated[updated.length - 1] = { role: 'assistant', content: fullResponse };
          return updated;
        });
      },
      () => setIsStreaming(false),
      (err) => {
        setMessages(prev => {
          const updated = [...prev];
          updated[updated.length - 1] = {
            role: 'assistant',
            content: `Error: ${err}. Ensure the backend is running on http://localhost:8000`,
          };
          return updated;
        });
        setIsStreaming(false);
      }
    );
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend(); }
  };

  const markdownComponents = {
    code({ node, inline, className, children, ...props }) {
      const match = /language-(\w+)/.exec(className || '');
      if (!inline && match) {
        return <CodeBlock code={String(children).replace(/\n$/, '')} language={match[1]} />;
      }
      return <code className={className} {...props}>{children}</code>;
    },
  };

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {messages.length === 0 ? (
          <div className="empty-state" style={{ flex: 1 }}>
            <div className="empty-state-icon">
              <Icon name="terminal" />
            </div>
            <div className="empty-state-title">OpsDrishti</div>
            <div className="empty-state-description">
              Ask about CI/CD pipelines, Docker, Jenkins, AWS, or paste a build log for analysis.
            </div>
            <div className="chat-suggestions" style={{ marginTop: '24px', justifyContent: 'center' }}>
              {SUGGESTIONS.map((s) => (
                <button key={s} className="chat-suggestion" onClick={() => handleSend(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg, i) => (
            <div key={i} className={`chat-message ${msg.role}`}>
              <div className={`chat-avatar ${msg.role}`}>
                {msg.role === 'assistant' ? 'AI' : 'U'}
              </div>
              <div className="chat-bubble">
                {msg.role === 'assistant' && msg.content === '' ? (
                  <div className="typing-indicator"><span /><span /><span /></div>
                ) : msg.role === 'assistant' ? (
                  <ReactMarkdown components={markdownComponents}>{msg.content}</ReactMarkdown>
                ) : (
                  <p>{msg.content}</p>
                )}
              </div>
            </div>
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-container">
        <div className="chat-input-wrapper">
          <textarea
            ref={inputRef}
            className="chat-input"
            placeholder="Ask about CI/CD, Docker, Jenkins, or paste a build log..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={1}
            disabled={isStreaming}
          />
          <button
            className="chat-send-btn"
            onClick={() => handleSend()}
            disabled={!input.trim() || isStreaming}
          >
            <Icon name="send" />
          </button>
        </div>
      </div>
    </div>
  );
}
