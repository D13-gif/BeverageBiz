export function LoadingState({ label = 'Memuat data…' }: { label?: string }) {
  return <div className="loading-state" role="status"><span className="spinner" />{label}</div>
}

export function EmptyState({ title, detail, action }: { title: string; detail: string; action?: React.ReactNode }) {
  return <div className="empty-state"><span className="empty-icon" aria-hidden="true">◇</span><h3>{title}</h3><p>{detail}</p>{action}</div>
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return <div className="alert alert-error" role="alert"><span>{message}</span>{onRetry && <button className="text-button" type="button" onClick={onRetry}>Coba lagi</button>}</div>
}

export function Toast({ message, kind = 'success' }: { message: string; kind?: 'success' | 'error' }) {
  if (!message) return null
  return <div className={`toast toast-${kind}`} role={kind === 'error' ? 'alert' : 'status'}>{message}</div>
}
