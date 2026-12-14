import { useId, useState } from 'react'
import './TopicCards.css'

function TopicScreenshot({ node, versions, onOpenAsset }) {
  const title = node.title || node.filename
  return (
    <li className="topic-screenshot">
      <button className="topic-preview" type="button" onClick={() => onOpenAsset(node.id)}>
        <img src={`/api/assets/${encodeURIComponent(node.id)}/image`} loading="lazy" alt="" />
        <span className="topic-preview-copy">
          <strong>{title}</strong>
          {node.filename !== title && <small>{node.filename}</small>}
          {node.excerpt && <span className="topic-excerpt">{node.excerpt}</span>}
        </span>
      </button>
      {versions.length > 0 && (
        <details className="topic-versions">
          <summary>{versions.length + 1} versions</summary>
          <ul aria-label="Other captures">
            {versions.map(version => (
              <li key={version.id}>
                <button type="button" onClick={() => onOpenAsset(version.id)}>
                  {version.filename || version.title}
                </button>
              </li>
            ))}
          </ul>
        </details>
      )}
    </li>
  )
}

function TopicCard({ topic, nodesById, expanded, onToggle, onExploreTopic, onOpenAsset, onFeedback }) {
  const detailId = useId()
  const members = topic.members.map(id => nodesById.get(id)).filter(Boolean)
  const highlights = topic.highlights.map(id => nodesById.get(id)).filter(Boolean).slice(0, 5)
  const saved = topic.feedback_state === 'saved'
  const [pending, setPending] = useState(false)
  const [feedbackError, setFeedbackError] = useState('')

  async function applyFeedback(state) {
    setPending(true)
    setFeedbackError('')
    try {
      await onFeedback(topic.id, state)
    } catch (err) {
      setFeedbackError(err.message || 'Could not update this topic. Please try again.')
    } finally {
      setPending(false)
    }
  }

  return (
    <li className="topic-card">
      <h3>
        <button className="topic-disclosure" type="button" onClick={onToggle}
          aria-expanded={expanded} aria-controls={detailId}>
          <span className="topic-card-title">{topic.title}</span>
          <span className="topic-count">
            {saved && <span className="topic-saved">Saved · </span>}
            {members.length} {members.length === 1 ? 'screenshot' : 'screenshots'}
          </span>
          <span className="topic-chevron" aria-hidden="true" />
        </button>
      </h3>
      <p className="topic-summary">{topic.summary}</p>
      <div className="topic-detail" id={detailId} hidden={!expanded}>
        {expanded && (
          <>
            <ul className="topic-source-list" aria-label="Related screenshots">
              {highlights.map(node => (
                <TopicScreenshot key={node.id} node={node}
                  versions={members.filter(item => item.id !== node.id && item.representative_id === node.id)}
                  onOpenAsset={onOpenAsset} />
              ))}
            </ul>
            <div className="topic-card-actions">
              <button className="quiet-button topic-map-link" type="button" onClick={() => onExploreTopic(topic.id)}>
                Explore on map <span aria-hidden="true">→</span>
              </button>
              {onFeedback && (
                <>
                  <button className="plain-button" type="button" disabled={pending || saved}
                    onClick={() => applyFeedback('saved')}>{saved ? 'Saved' : 'Save topic'}</button>
                  <button className="plain-button" type="button" disabled={pending}
                    onClick={() => applyFeedback('dismissed')}>Dismiss</button>
                </>
              )}
            </div>
            {feedbackError && <p className="topic-error" role="alert">{feedbackError}</p>}
          </>
        )}
      </div>
    </li>
  )
}

export default function TopicCards({ data, onExploreTopic, onOpenAsset, onRefresh, onFeedback, loading, error }) {
  const headingId = useId()
  const [expandedId, setExpandedId] = useState(null)
  const topicsById = new Map((data?.topics || []).map(topic => [topic.id, topic]))
  const nodesById = new Map((data?.nodes || []).map(node => [node.id, node]))
  const topics = (data?.home_topic_ids || [])
    .map(id => topicsById.get(id))
    .filter(topic => topic && topic.feedback_state !== 'dismissed')
    .slice(0, 5)

  return (
    <section className="home-topics" aria-labelledby={headingId} aria-busy={loading}>
      <div className="home-topics-header">
        <h2 id={headingId}>Topics worth revisiting</h2>
        <button className="quiet-button" type="button" disabled={loading} onClick={onRefresh}>
          {loading ? 'Refreshing…' : 'Refresh'}
        </button>
      </div>
      {error && <p className="topic-error" role="alert">{error.message || String(error)}</p>}
      {topics.length > 0 ? (
        <ul className="topic-card-list">
          {topics.map(topic => (
            <TopicCard key={topic.id} topic={topic} nodesById={nodesById}
              expanded={expandedId === topic.id}
              onToggle={() => setExpandedId(current => current === topic.id ? null : topic.id)}
              onOpenAsset={onOpenAsset} onExploreTopic={onExploreTopic} onFeedback={onFeedback} />
          ))}
        </ul>
      ) : loading ? (
        <p className="topics-state" role="status">Finding connections in your library…</p>
      ) : !error && (
        <p className="topics-state">No topics to revisit yet. Suggestions appear here when your indexed screenshots share a topic.</p>
      )}
    </section>
  )
}
