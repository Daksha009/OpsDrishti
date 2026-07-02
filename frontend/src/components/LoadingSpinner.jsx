/**
 * Loading spinner component with animated dots.
 */

export default function LoadingSpinner({ text = 'Loading' }) {
  return (
    <div className="loading-spinner">
      <span>{text}</span>
      <div className="dot"></div>
      <div className="dot"></div>
      <div className="dot"></div>
    </div>
  );
}
