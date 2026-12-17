import { useRef, useState } from 'react'
import overview from '../../../product-evolution.png'
import capture from '../../../evolution/01-capture.png'
import indexImage from '../../../evolution/02-index.png'
import connect from '../../../evolution/03-connect.png'
import ask from '../../../evolution/04-ask.png'
import learn from '../../../evolution/05-learn.png'
import apply from '../../../evolution/06-apply.png'
import track from '../../../evolution/07-track.png'

const chapters = [
  { name: 'Overview', image: overview, file: 'product-evolution.png',
    alt: 'A saved rice recipe becomes a searchable source, a cited answer and an experiment. The cook records how the rice turned out.',
    story: 'The first Mac prototype helped you find a saved image. Now you can check an answer against the original, try the idea and keep a record of what worked.' },
  { name: 'Capture', image: capture, file: '01-capture.png', range: [1, 2],
    alt: 'Tesseract reads “Simmer for 15 min” from the screenshot. A separate note says “Try this on Sunday”.',
    story: 'OCR reads the words. Optional local vision describes what’s in the image. A bowl of rice can suggest Recipes even when the screenshot has no readable text.' },
  { name: 'Index', image: indexImage, file: '02-index.png', range: [3, 5],
    alt: 'Keyword and semantic rankings come together in PostgreSQL. The unit of retrieval is a whole screenshot.',
    story: 'Search combines words and meaning. If local vision described the bowl, “bowl of rice” can find the screenshot even if the recipe never mentions a bowl. The result labels the visual match separately.' },
  { name: 'Connect', image: connect, file: '03-connect.png', range: [6, 9],
    alt: 'The rice recipe belongs to Recipes and links to the Meal prep goal. Dashed lines mark possible connections to other saved meals.',
    story: 'A single suggested pair grew into a topic map. You choose a goal link. MindVault can surface other screenshots through similar text, even if you never filed them together.' },
  { name: 'Ask', image: ask, file: '04-ask.png', range: [10, 13],
    alt: 'The question “How long should the rice simmer?” leads to a highlighted recipe passage and the cited answer “15 min [1]”.',
    story: 'A visual clue can help Ask find the recipe. The cooking time still needs a passage from the screenshot. Without supporting text, Ask can show a possible image for you to check without citing it.' },
  { name: 'Learn', image: learn, file: '05-learn.png', range: [14, 22],
    alt: 'Useful and Applied affect reminders. Confirming Recipes gives the category matcher an example for future suggestions.',
    story: 'Your corrections help MindVault recognize similar screenshots. Marking a reminder Applied tells MindVault that you used the idea. How did it turn out?' },
  { name: 'Apply', image: apply, file: '06-apply.png', range: [23, 23], page: 'actions', link: 'Open Actions',
    alt: 'Use this answer turns the cited 15-minute simmer time into an experiment with a Sunday review date.',
    story: 'You can turn a screenshot or a cited answer into a task, decision, draft or experiment. Set a review date and the plan comes back in your briefing.' },
  { name: 'Track', image: track, file: '07-track.png', range: [24, 24], page: 'analytics', link: 'Open Analytics',
    alt: 'A Sunday review asks how the experiment went. The cook chooses Worked and writes that the rice came out fluffy.',
    story: 'You can mark an action done, then record the result when you know it. Knowledge impact shows your outcomes. You choose whether each result should influence suggestions.' },
]

export function decisionLabel(range) {
  if (!range) return 'All decisions'
  const [first, last] = range.map(n => String(n).padStart(2, '0'))
  return first === last ? 'Decision ' + first : 'Decisions ' + first + '–' + last
}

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
      {slide.page ? <a href={'#' + slide.page}>{slide.link} →</a>
        : <button onClick={() => onTry(slide.name === 'Ask' ? 'Ask' : 'Search')}>Try it live ↓</button>}
    </div>
    <div className="story-note" aria-live="polite">
      <p><strong>{slide.range ? 'What changed' : 'The story so far'}</strong> {slide.story}</p>
      <button onClick={() => onHistory(slide.range)}>
        {decisionLabel(slide.range)} ↓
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
