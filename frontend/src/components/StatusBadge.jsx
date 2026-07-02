/**
 * Status badge — clean, no emojis.
 */

export default function StatusBadge({ status }) {
  const config = {
    SUCCESS:  { class: 'badge-success', label: 'Success' },
    FAILURE:  { class: 'badge-error',   label: 'Failed' },
    UNSTABLE: { class: 'badge-warning', label: 'Unstable' },
    RUNNING:  { class: 'badge-info',    label: 'Running' },
    ABORTED:  { class: 'badge-warning', label: 'Aborted' },
    CRITICAL: { class: 'badge-error',   label: 'Critical' },
    WARNING:  { class: 'badge-warning', label: 'Warning' },
    INFO:     { class: 'badge-info',    label: 'Info' },
  };

  const { class: cls, label } = config[status] || config.INFO;

  return (
    <span className={`badge ${cls}`}>
      <span className="badge-dot" />
      {label}
    </span>
  );
}
