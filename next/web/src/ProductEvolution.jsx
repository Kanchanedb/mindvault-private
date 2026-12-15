import { useEffect, useRef, useState } from 'react'
import EvolutionStory, { decisionLabel } from './EvolutionStory'
import EvolutionLive from './EvolutionLive'
import EvolutionArt from './EvolutionArt'
import './ProductEvolution.css'


function LibrarySnapshot({ api, librarySize, liveRef, ...liveProps }) {
  const [report, setReport] = useState(null)
  const [failed, setFailed] = useState(false)
  const [refresh, setRefresh] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    const { signal } = controller
    let pending = false
    async function load() {
      if (document.hidden || pending) return
      pending = true
      try {
        const data = await api('/api/analytics', { cache: 'no-store', signal })
        if (!signal.aborted) {
          setReport(data)
          setFailed(false)
        }
      } catch {
        if (!signal.aborted) setFailed(true)
      } finally { pending = false }
    }
    load()
    const timer = setInterval(load, 15000)
    document.addEventListener('visibilitychange', load)
    return () => {
      controller.abort()
      clearInterval(timer)
      document.removeEventListener('visibilitychange', load)
    }
  }, [api, librarySize, refresh])

  const counts = report?.summary
  return <div ref={liveRef} className="evo-snapshot">
    <div className="snapshot-bar">
      <strong>Your library</strong>
      {failed ? <span role="status">Counts unavailable. <button className="link-button" onClick={() => setRefresh(n => n + 1)}>Retry</button></span>
        : counts ? <span>Updates every 15 seconds</span> : <span>Checking local counts…</span>}
    </div>
    {counts && !failed && <dl className="snapshot-counts">
      {[
        ['capture', 'Saved', counts.total],
        ['index', 'With text', counts.with_text],
        ['search', 'Indexed', counts.indexed],
        ['graph', 'Goal or project links', counts.total - counts.unlinked],
        ['feedback', 'Marked applied', counts.applied],
      ].map(([kind, label, value]) => <div key={kind}>
        <EvolutionArt kind={kind} /><dt>{label}</dt><dd>{value}</dd>
      </div>)}
    </dl>}
    <EvolutionLive api={api} categories={report?.categories || []} {...liveProps} />
  </div>
}

export default function ProductEvolution({ api, librarySize, ...liveProps }) {
  const liveRef = useRef(null)
  const history = useRef(null)
  const [mode, setMode] = useState('Search')
  const [range, setRange] = useState(null)
  function showHistory(nextRange) {
    setRange(nextRange || null)
    setQuery('')
    setTrack('')
    history.current.open = true
    history.current.querySelector('summary').focus({ preventScroll: true })
    history.current.scrollIntoView({ block: 'start' })
  }
  function tryLive(tool) {
    setMode(tool)
    requestAnimationFrame(() => {
      liveRef.current?.querySelector('input').focus({ preventScroll: true })
      liveRef.current?.scrollIntoView({ block: 'start' })
    })
  }
  const [record, setRecord] = useState(null)
  const [attempt, setAttempt] = useState(0)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')
  const [track, setTrack] = useState('')
  const [expanded, setExpanded] = useState([])

  useEffect(() => {
    const controller = new AbortController()
    if (!attempt) window.scrollTo(0, 0)
    setError('')
    api('/api/product-evolution', { cache: 'no-store', signal: controller.signal })
      .then(data => {
        if (!controller.signal.aborted) setRecord(data)
      })
      .catch(err => {
        if (!controller.signal.aborted) setError(err.message)
      })
    return () => controller.abort()
  }, [api, attempt])

  const { entries = [], pending = [] } = record || {}
  const tracks = [...new Set(entries.map(entry => entry.track))].sort()
  const term = query.trim().toLowerCase()
  const visible = entries.filter(entry => (!range || (+entry.id >= range[0] && +entry.id <= range[1]))
    && (!track || entry.track === track)
    && Object.values(entry).join(' ').toLowerCase().includes(term))
  const allOpen = visible.every(entry => expanded.includes(entry.id))

  return <section className="evolution" aria-label="Product evolution">
    <EvolutionStory onHistory={showHistory} onTry={tryLive} />
    <LibrarySnapshot api={api} librarySize={librarySize} liveRef={liveRef} mode={mode} setMode={setMode} {...liveProps} />
    <details ref={history} className="evolution-archive">
      <summary>Decision history{record && ' (' + entries.length + ')'}</summary>
      {error ? <p role="alert">Couldn’t load the decision history. {error}{' '}
        <button className="link-button" onClick={() => setAttempt(n => n + 1)}>Try again</button></p>
        : !record ? <p role="status">Loading milestones…</p> : <>
          <div className="evolution-intro">
            {range ? <button className="link-button" onClick={() => setRange(null)}>{decisionLabel(range)} · Show all</button>
              : <p>Explore the evidence and trade-offs behind each change.</p>}
            <a href="/api/product-evolution?download=true" download>Download Markdown ↓</a>
          </div>
          <div className="evolution-controls">
            <label>Find a decision
              <input type="search" placeholder="Try OCR, iPhone or vision" value={query} onChange={e => setQuery(e.target.value)} />
            </label>
            <label>Area
              <select value={track} onChange={e => setTrack(e.target.value)}>
                <option value="">All areas</option>
                {tracks.map(name => <option key={name}>{name}</option>)}
              </select>
            </label>
            <button className="link-button" disabled={!visible.length}
              onClick={() => setExpanded(allOpen ? [] : visible.map(item => item.id))}>
              {visible.length && allOpen ? 'Collapse all' : 'Expand all'}
            </button>
          </div>
          <div className="evolution-count" role="status">{visible.length} of {entries.length} milestones
            {record.updated && ' · Updated ' + record.updated}</div>
          {!visible.length && <p>No matching milestones. <button className="link-button" onClick={() => {
            setQuery('')
            setTrack('')
            setRange(null)
          }}>Clear filters</button></p>}
          <ol className="evolution-path">
            {visible.map(entry => <li key={entry.id}>
              <span className="evolution-number" aria-hidden="true">{entry.id}</span>
              <article>
                <div className="evolution-meta">
                  <span>{entry.date}</span><span>{entry.track}</span>
                  <span className={entry.status === 'Implemented' ? 'shipped' : ''}>{entry.status}</span>
                </div>
                <h2>{entry.title}</h2>
                <p>{entry.decision}</p>
                <button className="link-button" aria-expanded={expanded.includes(entry.id)}
                  aria-controls={'why-' + entry.id} aria-label={'Why this changed — ' + entry.title}
                  onClick={() => setExpanded(ids => ids.includes(entry.id) ? ids.filter(id => id !== entry.id) : [...ids, entry.id])}>
                  Why this changed <span aria-hidden="true">{expanded.includes(entry.id) ? '−' : '+'}</span>
                </button>
                <dl id={'why-' + entry.id} hidden={!expanded.includes(entry.id)}>
                  <dt>What prompted it</dt><dd>{entry.trigger}</dd>
                  <dt>Trade-off</dt><dd>{entry['trade-off']}</dd>
                  <dt>Evidence</dt><dd>{entry.evidence}</dd>
                </dl>
              </article>
            </li>)}
          </ol>
          {pending.length > 0 && <aside className="evolution-open">
            <h2>Open decisions</h2>
            <ul>{pending.map(item => <li key={item}>{item}</li>)}</ul>
          </aside>}
        </>}
    </details>
  </section>
}
