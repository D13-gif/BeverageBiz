export function KpiCard({ label, value, note, icon }: { label: string; value: string; note: string; icon: string }) {
  return <article className="kpi-card"><div className="kpi-heading"><span>{label}</span><span className="kpi-icon" aria-hidden="true">{icon}</span></div><strong>{value}</strong><small>{note}</small></article>
}
