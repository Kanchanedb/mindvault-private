import { useCallback, useEffect, useRef, useState } from 'react'
import { useCardVisibility } from './useCardVisibility'
import { DueActions, UseIdea } from './Actions'
import './DailyBriefing.css'

const labels = { revisit: 'Worth revisiting', goal: 'For a goal', connection: 'Possible connection' }

function save(api, id, action) {
  return api(`/api/briefing/${id}`, {
    method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action }),
  })
}

function Pick({ item, onOpen, onShown, onAction, busy }) {
  const card = useCardVisibility(item.shown ? null : item.id, onShown)
  const useful = item.rating === 'useful'
  return <li ref={card} className={`briefing-card briefing-${item.kind}`}>
    <h3>{labels[item.kind]}</h3>
    <p>{item.reason}</p>
    <button type="button" className="briefing-source" onClick={() => onOpen(item)}
      aria-label={`Open screenshot · ${item.filename}`}>
      <img src={`/api/assets/${item.id}/image`} alt="" loading="lazy" />
      <span>
        <strong>{item.excerpt.startsWith(item.title) ? item.filename : item.title}</strong>
        <span className="briefing-quote">{item.excerpt}</span>
      </span>
    </button>
    {item.related && <button type="button" className="briefing-companion" onClick={() => onOpen(item.related)}
      aria-label={`Open related screenshot · ${item.related.filename}`}>
      <strong>Compare with {item.related.title}</strong>
      <span className="briefing-quote">{item.related.excerpt}</span>
    </button>}
    <div className="briefing-actions" role="group" aria-label={`Briefing feedback for ${item.title}`}>
      <button type="button" disabled={busy} aria-pressed={useful}
        onClick={() => onAction(item, useful ? 'clear_rating' : 'useful')}>{useful ? '✓ Useful' : 'Useful'}</button>
      <button type="button" disabled={busy} onClick={() => onAction(item, 'off_topic')}>Off topic</button>
      <button type="button" disabled={busy} onClick={() => onAction(item, 'snooze')}>Snooze 7 days</button>
      <button type="button" disabled={busy} onClick={() => onAction(item, 'applied')}>Applied</button>
      <UseIdea sources={item.related ? [item, item.related] : [item]} origin="briefing" goalId={item.goal_id} />
    </div>
  </li>
}

function FeedbackHistory({ items, onOpen, onAction, busy }) {
  return <details className="briefing-history">
    <summary>Briefing feedback and snoozes ({items.length})</summary>
    <p>These choices apply to your daily briefing. Goal feedback stays separate.</p>
    {items.map(item => <div key={item.id}>
      <button type="button" className="briefing-history-source" onClick={() => onOpen(item)}>{item.title}</button>
      {item.rating && <button type="button" disabled={busy} onClick={() => onAction(item, 'clear_rating')}>
        Undo {item.rating === 'useful' ? 'useful' : 'off topic'}
      </button>}
      {item.snoozed_until && <button type="button" disabled={busy} onClick={() => onAction(item, 'unsnooze')}>
        Undo snooze until {new Date(item.snoozed_until).toLocaleDateString()}
      </button>}
      {item.applied_at && <button type="button" disabled={busy} onClick={() => onAction(item, 'clear_applied')}>
        Undo applied
      </button>}
    </div>)}
  </details>
}

export default function DailyBriefing({ api, onOpen, onActivity, refreshToken }) {
  const [data, setData] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState(null)
  const requestId = useRef(0)

  const reload = useCallback(async () => {
    const request = ++requestId.current
    try {
      const response = await api('/api/briefing')
      if (request === requestId.current) {
        setData(response)
        setError('')
      }
    } catch (err) {
      if (request === requestId.current) setError(err.message)
    }
  }, [api])

  useEffect(() => {
    reload()
    function sync() {
      if (document.visibilityState === 'visible') reload()
    }
    document.addEventListener('visibilitychange', sync)
    return () => {
      ++requestId.current
      document.removeEventListener('visibilitychange', sync)
    }
  }, [reload, refreshToken])

  useEffect(() => {
    if (!data?.next_day) return
    const timer = setTimeout(() => {
      if (document.visibilityState === 'visible') reload()
    }, Math.max(1000, Date.parse(data.next_day) - Date.now() + 250))
    return () => clearTimeout(timer)
  }, [data?.next_day, reload])

  async function shown(id) {
    try {
      await save(api, id, 'shown')
    } catch (err) {
      setError(`Couldn't remember this visit. ${err.message}`)
    }
  }

  async function act(item, action) {
    const messages = {
      useful: ['Marked useful for future briefings.', 'clear_rating'],
      off_topic: ['Hidden from future briefings.', item.rating === 'useful' ? 'useful' : 'clear_rating'],
      snooze: ['Snoozed for 7 days.', 'unsnooze'],
      applied: ['Marked as applied and removed from reminders.', 'clear_applied'],
      clear_rating: ['Rating removed.'],
      unsnooze: ['Snooze removed.'],
      clear_applied: ['Applied mark removed.'],
    }
    setBusy(true)
    setError('')
    setNotice(null)
    try {
      await save(api, item.id, action)
      const [message, undo] = messages[action]
      setNotice({ item, message, undo })
      await reload()
      onActivity?.()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const date = data && new Date(data.date + 'T12:00:00').toLocaleDateString(undefined,
    { weekday: 'short', month: 'short', day: 'numeric' })

  return <details className="daily-briefing" open>
    <summary>
      <span className="briefing-heading">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M2 18h20M5 21h14M6 15a6 6 0 0 1 12 0M12 2v3m-9 1 2 2m16-2-2 2M1 13h2m18 0h2" />
        </svg>
        Today’s briefing
      </span>
      {date && <time dateTime={data.date}>{date}</time>}
    </summary>
    {error && <div role="alert"><span>{error}</span>
      <button type="button" className="quiet-button" onClick={reload}>Refresh</button>
    </div>}
    {notice && <div role="status">
      <span>{notice.message}</span>
      {notice.undo && <button type="button" disabled={busy}
        onClick={() => act(notice.item, notice.undo)}>Undo</button>}
    </div>}
    {!data && !error && <p role="status">Looking through your saved screenshots…</p>}
    {data && <>
      <DueActions items={data.reviews} />
      {data.items.length ? <ul className="briefing-picks" aria-busy={busy}>
        {data.items.map(item => <Pick key={item.id} item={item} onOpen={onOpen}
          onShown={shown} onAction={act} busy={busy} />)}
      </ul> : !data.reviews?.length && <p className="briefing-empty">{data.library_count
        ? 'Nothing to revisit today. MindVault checks for related screenshots and brings back older material after a week.'
        : 'Save screenshots to see connections and reminders here. Notes and goals are optional.'}</p>}
      {data.history.length > 0 && <FeedbackHistory items={data.history} onOpen={onOpen} onAction={act} busy={busy} />}
    </>}
  </details>
}
