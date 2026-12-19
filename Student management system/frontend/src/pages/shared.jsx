export function State({ loading, error, reload }) {
  if (loading) return <p className="muted" role="status">Loading…</p>
  if (error) return <div className="notice error" role="alert">{error} <button className="secondary small" onClick={reload}>Retry</button></div>
  return null
}

export function Heading({ eyebrow, title, description, children }) {
  return <div className="page-heading"><div><p className="eyebrow">{eyebrow}</p><h1>{title}</h1>{description && <p className="muted">{description}</p>}</div>{children}</div>
}

export function Pager({ meta, onPage }) {
  if (!meta) return null
  return <div className="pager"><span>{meta.total} total · Page {meta.page} of {Math.max(meta.pages, 1)}</span><div><button className="secondary small" disabled={meta.page <= 1} onClick={() => onPage(meta.page - 1)}>Previous</button> <button className="secondary small" disabled={meta.page >= meta.pages} onClick={() => onPage(meta.page + 1)}>Next</button></div></div>
}

export function Field({ name, label, value, onChange, error, type = 'text', options, ...props }) {
  return <label>{label}{options ? <select value={value ?? ''} onChange={e => onChange(name, e.target.value)} {...props}>{options.map(option => <option key={option.value} value={option.value}>{option.label}</option>)}</select> : <input type={type} value={value ?? ''} onChange={e => onChange(name, e.target.value)} {...props} />}{error && <span className="field-error">{error}</span>}</label>
}
