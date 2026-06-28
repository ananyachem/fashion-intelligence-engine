export function PageState({
  loading,
  error,
}: {
  loading: boolean;
  error: string | null;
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
      </div>
    );
  return null;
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
