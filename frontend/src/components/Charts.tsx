type ChartSeries = { name: string; values: number[]; color: string }

export function LineChart({ labels, series, valueFormat }: { labels: string[]; series: ChartSeries[]; valueFormat?: (value: number) => string }) {
  if (!labels.length || !series.some(item => item.values.length)) return <div className="chart-empty">Belum ada data untuk grafik ini.</div>
  const width = 720
  const height = 250
  const margins = { left: 48, right: 12, top: 16, bottom: 30 }
  const allValues = series.flatMap(item => item.values).filter(Number.isFinite)
  const min = Math.min(0, ...allValues)
  const max = Math.max(1, ...allValues)
  const x = (index: number) => margins.left + (index / Math.max(labels.length - 1, 1)) * (width - margins.left - margins.right)
  const y = (value: number) => height - margins.bottom - ((value - min) / (max - min || 1)) * (height - margins.top - margins.bottom)
  const ticks = Array.from({ length: 4 }, (_, index) => min + (max - min) * index / 3)
  const labelIndices = [...new Set([0, Math.floor((labels.length - 1) / 2), labels.length - 1])]
  return (
    <div className="chart-container">
      <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={series.map(item => item.name).join(', ')}>
        {ticks.map(tick => <g key={tick}><line x1={margins.left} x2={width - margins.right} y1={y(tick)} y2={y(tick)} className="chart-grid" /><text x={margins.left - 8} y={y(tick) + 4} textAnchor="end" className="chart-axis">{valueFormat ? valueFormat(tick) : Math.round(tick).toLocaleString('id-ID')}</text></g>)}
        {series.map(item => {
          const points = item.values.map((value, index) => `${x(index)},${y(value)}`).join(' ')
          return <polyline key={item.name} points={points} fill="none" stroke={item.color} strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" />
        })}
        {labelIndices.map(index => <text key={index} x={x(index)} y={height - 7} textAnchor={index === 0 ? 'start' : index === labels.length - 1 ? 'end' : 'middle'} className="chart-axis">{labels[index]}</text>)}
      </svg>
      <div className="chart-legend">{series.map(item => <span key={item.name}><i style={{ backgroundColor: item.color }} />{item.name}</span>)}</div>
    </div>
  )
}
