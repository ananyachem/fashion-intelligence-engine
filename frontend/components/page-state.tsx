export function PageState({
  loading,
  error,
  onRetry,
}: {
  loading: boolean;
  error: string | null;
  onRetry?: () => void;
}) {
  if (loading)
    return <div className="py-20 text-center text-sm text-muted">Loading…</div>;
  if (error)
    return (
      <div className="py-20 text-center text-sm text-rose-600">
        {error}
        <div className="mt-1 text-muted">
          Make sure the backend is running on http://localhost:8000 and you have
          run the pipeline at least once (click “Run AI analysis”).
        </div>
        {onRetry && (
          <button
            onClick={onRetry}
            className="mt-4 rounded-md border border-line px-3 py-1.5 text-xs font-medium text-ink hover:bg-surface"
          >
            Retry
          </button>
        )}
      </div>
    );
  return null;
}

export function EmptyState({
  title,
  detail,
  action,
}: {
  title: string;
  detail?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="rounded-lg border border-dashed border-line bg-white py-12 text-center">
      <div className="text-sm font-medium text-ink">{title}</div>
      {detail && <div className="mx-auto mt-1 max-w-xl text-sm text-muted">{detail}</div>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function PageHeader({
  title,
  subtitle,
  right,
}: {
  title: string;
  subtitle?: string;
  right?: React.ReactNode;
}) {
  return (
    <div className="mb-6 flex items-end justify-between gap-4">
      <div>
        <h1 className="text-xl font-semibold tracking-tight">{title}</h1>
        {subtitle && <p className="mt-0.5 text-sm text-muted">{subtitle}</p>}
      </div>
      {right}
    </div>
  );
}
