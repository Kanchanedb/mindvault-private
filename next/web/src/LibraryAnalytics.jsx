import { useEffect, useState } from 'react'
import './LibraryAnalytics.css'

const numbers = new Intl.NumberFormat()
const percent = new Intl.NumberFormat(undefined, { style: 'percent', maximumFractionDigits: 1 })

function Metric({ label, value }) {
  return <div><dt>{label}</dt><dd>{numbers.format(value)}</dd></div>
}

function Bar({ value, total }) {
  return <span className="analytics-track" aria-hidden="true">
    <span style={{ width: total ? `${100 * value / total}%` : '0%' }} />
  </span>
}

function Coverage({ summary }) {
  const { total, with_text, indexed, reviewed, unlinked, without_notes } = summary
  return <section className="analytics-panel">
    <h2>Library coverage</h2>
    <p>Share of all saved screenshots</p>
    <ul className="analytics-list">
      {[
        ['Text available', with_text],
        ['Indexed for semantic search', indexed],
        ['Reviewed by you', reviewed],
      ].map(([label, count]) => <li key={label}>
        <div className="analytics-line">
          <span>{label}</span>
          <strong>{numbers.format(count)} · {percent.format(count / total)}</strong>
        </div>
        <Bar value={count} total={total} />
      </li>)}
    </ul>
    <dl className="analytics-context">
      <Metric label="Without a goal or project" value={unlinked} />
      <Metric label="Without a note" value={without_notes} />
    </dl>
    <p>Links and notes are optional. A screenshot can count in both groups.</p>
  </section>
}

function FeedbackGroup({ title, counts }) {
  const { useful_shown, rated_shown, shown, useful, off_topic, snoozed } = counts
  return <div className="analytics-feedback">
    <div className="analytics-line">
      <h3>{title}</h3>
      {rated_shown > 0 && <strong>{percent.format(useful_shown / rated_shown)} useful</strong>}
    </div>
    <p>{numbers.format(shown)} shown · {rated_shown
      ? `${numbers.format(useful_shown)} useful out of ${numbers.format(rated_shown)} rated`
      : 'No ratings on shown items yet'}</p>
    <dl className="analytics-tally">
      <Metric label="Useful" value={useful} />
      <Metric label="Off topic" value={off_topic} />
      <Metric label="Snoozed now" value={snoozed} />
    </dl>
  </div>
}

function Feedback({ feedback }) {
  return <section className="analytics-panel">
    <h2>Recommendation feedback</h2>
    <p>Totals include All related. Percentages use only recommendations you saw and rated.</p>
    <FeedbackGroup title="Goal suggestions" counts={feedback.goals} />
    <FeedbackGroup title="Daily briefing" counts={feedback.briefing} />
    <details>
      <summary>How feedback is counted</summary>
      <p>Each screenshot counts once per goal or project and once across daily briefings. Repeated views keep the same count.</p>
      <p>Totals include current ratings from All related, even if a screenshot has never appeared in Suggestions. The percentage uses only items that have been shown and have a rating.</p>
    </details>
  </section>
}

function Breakdown({ goals, categories, total, onBrowse }) {
  const byGoal = Boolean(goals)
  const entries = goals || categories
  const focused = goals?.filter(goal => goal.has_focus).length
  const goalCount = goals?.filter(goal => goal.kind === 'goal').length
  const projectCount = goals?.filter(goal => goal.kind === 'project').length
  return <section className="analytics-panel">
    <h2>{byGoal ? 'Goals and projects' : 'Categories'}</h2>
    {entries.length > 0 ? <>
      <p>{byGoal
        ? `${goalCount} ${goalCount === 1 ? 'goal' : 'goals'} · ${projectCount} ${projectCount === 1 ? 'project' : 'projects'} · ${focused} with a focus`
        : 'Select a category to see its screenshots.'}</p>
      <ul className="analytics-list">
        {entries.map(entry => <li key={entry.id || entry.name}>
          <button type="button" className={entry.kind || 'category'}
            aria-label={`View ${entry.kind || 'category'} · ${entry.name} · ${entry.count} ${entry.count === 1 ? 'screenshot' : 'screenshots'}`}
            onClick={() => onBrowse(byGoal ? { goalId: entry.id } : { category: entry.name })}>
            <span className="analytics-line">
              <span>
                {byGoal && <span className="analytics-kind">{entry.kind}</span>}
                {entry.name}
              </span>
              <strong>{numbers.format(entry.count)} <span aria-hidden="true">→</span></strong>
            </span>
            <Bar value={entry.count} total={total} />
          </button>
        </li>)}
      </ul>
      {byGoal && <p>Counts reflect saved links. Select a name to see the linked screenshots.</p>}
    </> : <p>{byGoal ? 'Create a goal or project in My library to track linked screenshots.' : 'No categories in use yet.'}</p>}
  </section>
}

export default function LibraryAnalytics({ api, onBrowse, librarySize, refreshToken }) {
  const [report, setReport] = useState(null)
  const [refresh, setRefresh] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    const { signal } = controller
    setLoading(true)
    setError('')
    api('/api/analytics', { signal, cache: 'no-store' })
      .then(data => { if (!signal.aborted) setReport(data) })
      .catch(err => { if (!signal.aborted) setError(err.message) })
      .finally(() => { if (!signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [api, librarySize, refreshToken, refresh])

  useEffect(() => {
    const resume = () => { if (document.visibilityState === 'visible') setRefresh(n => n + 1) }
    document.addEventListener('visibilitychange', resume)
    return () => document.removeEventListener('visibilitychange', resume)
  }, [])

  const summary = report?.summary
  return <div className="library-analytics" aria-busy={loading}>
    <div className="analytics-line analytics-header">
      <p>Across your whole library · Calculated on your Mac</p>
      <button type="button" className="quiet-button" disabled={loading} onClick={() => setRefresh(n => n + 1)}>
        {loading ? 'Refreshing…' : error ? 'Try again' : 'Refresh'}
      </button>
    </div>
    {error && <p role="alert">Couldn’t update library analytics. {error}</p>}
    {summary && !error && <>
      <dl className="analytics-overview">
        <Metric label="Screenshots saved" value={summary.total} />
        <Metric label="Added in past 7 days" value={summary.added_last_7_days} />
        <Metric label="Opened" value={summary.opened} />
        <Metric label="Marked applied" value={summary.applied} />
      </dl>
      {summary.total > 0
        ? <p>Each screenshot counts once under Opened and once under Marked applied, even after repeated use.</p>
        : <div className="analytics-panel">
            <h2>No screenshots saved yet</h2>
            <p>Use Add screenshots to get started. Your library coverage and feedback will appear here.</p>
          </div>}
      <div className="analytics-grid">
        {summary.total > 0 && <>
          <Coverage summary={summary} />
          <Feedback feedback={report.feedback} />
          <Breakdown categories={report.categories} total={summary.total} onBrowse={onBrowse} />
        </>}
        {(summary.total > 0 || report.goals.length > 0) &&
          <Breakdown goals={report.goals} total={summary.total} onBrowse={onBrowse} />}
      </div>
    </>}
  </div>
}
