import { useRef, useState } from 'react'
import overview from '../../../product-evolution.png'
import capture from '../../../evolution/01-capture.png'
import indexImage from '../../../evolution/02-index.png'
import connect from '../../../evolution/03-connect.png'
import ask from '../../../evolution/04-ask.png'
import learn from '../../../evolution/05-learn.png'

const chapters = [
  { name: 'Overview', image: overview, file: 'product-evolution.png',
    alt: 'A rice recipe moves through capture, indexing, connections, a cited answer and feedback.',
    story: 'The first Mac prototype helped you find a saved image. Today you can ask a question, check the exact line and tell MindVault whether the idea helped.' },
  { name: 'Capture', image: capture, file: '01-capture.png', range: [1, 2],
    alt: 'Tesseract reads “Simmer for 15 min” from the screenshot. A separate note says “Try this on Sunday”.',
    story: 'The first hurdle was reading a picture. Optical character recognition (OCR) turned pixels into editable words. You can always check them against the original.' },
  { name: 'Index', image: indexImage, file: '02-index.png', range: [3, 5],
    alt: 'Keyword and semantic rankings come together in PostgreSQL. The unit of retrieval is a whole screenshot.',
    story: 'Remembering the exact wording used to matter. Now PostgreSQL combines word matches with meaning from local embeddings. Safari on home Wi-Fi reaches the same Mac library.' },
  { name: 'Connect', image: connect, file: '03-connect.png', range: [6, 9],
    alt: 'The rice recipe belongs to Recipes and links to the Meal prep goal. Dashed lines mark possible connections to other saved meals.',
    story: 'A single suggested pair grew into a topic map. You choose a goal link. MindVault can surface other screenshots through similar text, even if you never filed them together.' },
  { name: 'Ask', image: ask, file: '04-ask.png', range: [10, 13],
    alt: 'The question “How long should the rice simmer?” leads to a highlighted recipe passage and the cited answer “15 min [1]”.',
    story: 'Early answers could show unrelated sources. Retrieval-augmented generation (RAG) now uses passages selected at question time. A factual reply points back to the evidence.' },
  { name: 'Learn', image: learn, file: '05-learn.png', range: [14, 21],
    alt: 'Useful and Applied affect reminders. Confirming Recipes gives the category matcher an example for future suggestions.',
    story: 'Fixed filing rules gave way to examples you confirm or reject. A provisional label needs your confirmation before it can teach the matcher. Tracking outcomes is still ahead.' },
]

export default function EvolutionStory({ onHistory, onTry }) {
  const [current, setCurrent] = useState(0)
  const modal = useRef(null)
  const slide = chapters[current]

  function keys(event) {
    if (event.altKey || event.metaKey || event.ctrlKey) return
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault()
      setCurrent(i => Math.max(0, Math.min(chapters.length - 1, i + (event.key === 'ArrowLeft' ? -1 : 1))))
    }
  }

  const navigation = <div className="story-paging">
    <button disabled={!current} onClick={() => setCurrent(current - 1)} aria-label="Previous slide">←</button>
    <span aria-live="polite">{current + 1} / {chapters.length}</span>
    <button disabled={current === chapters.length - 1} onClick={() => setCurrent(current + 1)} aria-label="Next slide">→</button>
  </div>

  return <section aria-label="Illustrated product history" className="evo-story" onKeyDown={keys}>
    <div className="story-steps" role="group" aria-label="Choose a chapter">
      {chapters.map(({ name }, i) =>
        <button key={name} aria-pressed={current === i} onClick={() => setCurrent(i)}>
          {i > 0 && <b aria-hidden="true">{i}</b>}{name}
        </button>)}
    </div>
    <button className="story-art" aria-label={'Enlarge illustration. ' + slide.alt} onClick={() => modal.current.showModal()}>
      <img src={slide.image} alt={slide.alt} />
    </button>
    <div className="story-tools">
      {navigation}
      <button className="story-zoom" onClick={() => modal.current.showModal()}>Enlarge</button>
      <a href={slide.image} download={slide.file}>Save image ↓</a>
      <button onClick={() => onTry(slide.name === 'Ask' ? 'Ask' : 'Search')}>Try it live ↓</button>
    </div>
    <div className="story-note" aria-live="polite">
      <p><strong>{slide.range ? 'What changed' : 'The story so far'}</strong> {slide.story}</p>
      <button onClick={() => onHistory(slide.range)}>
        {slide.range ? 'Decisions ' + slide.range.map(n => String(n).padStart(2, '0')).join('–') : 'All decisions'} ↓
      </button>
    </div>
    <dialog ref={modal} className="story-dialog" aria-label="Illustrated story" onClick={e => {
      if (e.target === modal.current) modal.current.close()
    }}>
      <div className="story-tools">
        {navigation}
        <a href={slide.image} target="_blank" rel="noreferrer">Full size ↗</a>
        <button onClick={() => modal.current.close()}>Close</button>
      </div>
      <img src={slide.image} alt={slide.alt} />
    </dialog>
  </section>
}
