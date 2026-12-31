import { useCallback, useEffect, useState, type FormEvent } from 'react'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { api, ApiError, type ResearchDetail, type ResearchItem } from './api'

const formatDate = (iso: string) =>
  new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })

export function Workspace({ onLoggedOut }: { onLoggedOut: () => void }) {
  const [items, setItems] = useState<ResearchItem[] | null>(null)
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [detail, setDetail] = useState<ResearchDetail | null>(null)
  const [question, setQuestion] = useState('')
  const [starting, setStarting] = useState(false)
  const [error, setError] = useState('')

  const running = items?.some((item) => item.status === 'running') ?? false
  const selectedStatus = items?.find((item) => item.id === selectedId)?.status

  const showError = useCallback(
    (e: unknown) => {
      if (e instanceof ApiError && e.status === 401) onLoggedOut()
      else setError((e as Error).message)
    },
    [onLoggedOut],
  )

  const refresh = useCallback(
    () => api.list().then((list) => { setItems(list); setError('') }).catch(showError),
    [showError],
  )

  useEffect(() => { void refresh() }, [refresh])

  // While something is running, check every 2 seconds.
  useEffect(() => {
    if (!running) return
    const timer = setInterval(refresh, 2000)
    return () => clearInterval(timer)
  }, [running, refresh])

  // Load the report when you select one, and again when its status changes.
  useEffect(() => {
    if (!selectedId) return
    let ignore = false
    api.get(selectedId)
      .then((data) => { if (!ignore) setDetail(data) })
      .catch((e) => { if (!ignore) showError(e) })
    return () => { ignore = true }
  }, [selectedId, selectedStatus, showError])

  function select(id: string | null) {
    setSelectedId(id)
    setDetail(null)
    setError('')
  }

  async function start(event: FormEvent) {
    event.preventDefault()
    setStarting(true)
    setError('')
    try {
      const created = await api.start(question)
      setItems((old) => [created, ...(old ?? [])])
      select(created.id)
      setQuestion('')
    } catch (e) {
      showError(e)
    } finally {
      setStarting(false)
    }
  }

  async function remove(id: string) {
    if (!confirm('Delete this research? This cannot be undone.')) return
    try {
      await api.remove(id)
      setItems((old) => old?.filter((item) => item.id !== id) ?? null)
      select(null)
    } catch (e) {
      showError(e)
    }
  }

  async function logout() {
    try {
      await api.logout()
      onLoggedOut()
    } catch (e) {
      showError(e)
    }
  }

  return (
    <div className="app">
      <header>
        <strong>Research Platform</strong>
        <nav>
          <button onClick={() => select(null)}>New research</button>
          <button onClick={logout}>Log out</button>
        </nav>
      </header>

      <main>
        {error && <p className="error" role="alert">{error}</p>}

        {!selectedId && (
          <form className="ask" onSubmit={start}>
            <h1><label htmlFor="question">What do you want to research?</label></h1>
            <textarea
              id="question"
              rows={4}
              required
              minLength={3}
              maxLength={1000}
              placeholder="Example: NVIDIA's financial performance in fiscal 2026"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
            />
            <button className="primary" disabled={starting || running}>
              {running ? 'Another research is running…' : 'Start research'}
            </button>
          </form>
        )}

        {selectedId && !detail && !error && <p className="muted">Loading…</p>}

        {selectedId && detail && (
          <article>
            <p className="muted">{formatDate(detail.created_at)}</p>
            <h1>{detail.question}</h1>

            {detail.status === 'running' && (
              <p className="notice" role="status">
                Searching and writing. This can take a few minutes. You can close this page;
                the report will be saved.
              </p>
            )}
            {detail.status === 'failed' && (
              <p className="error">
                This research did not finish. Start it again, or check the server log for the reason.
              </p>
            )}
            {detail.report && (
              <>
                <p className="notice">Written by AI. Check important numbers against the sources.</p>
                <div className="report">
                  {/* Raw HTML is ignored by react-markdown. Images are blocked because
                      loading one could send data to another website. */}
                  <Markdown
                    remarkPlugins={[remarkGfm]}
                    disallowedElements={['img']}
                    components={{
                      a: ({ href, children }) => (
                        <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>
                      ),
                      table: ({ children }) => (
                        <div className="table"><table>{children}</table></div>
                      ),
                    }}
                  >
                    {detail.report}
                  </Markdown>
                </div>
              </>
            )}
            {detail.status !== 'running' && (
              <button className="danger" onClick={() => remove(detail.id)}>Delete research</button>
            )}
          </article>
        )}
      </main>

      <aside aria-label="Past research">
        <h2>Past research</h2>
        {items === null && !error && <p className="muted">Loading…</p>}
        {items?.length === 0 && <p className="muted">Your reports will be saved here.</p>}
        <ul>
          {items?.map((item) => (
            <li key={item.id}>
              <button
                aria-current={item.id === selectedId}
                onClick={() => { if (item.id !== selectedId) select(item.id) }}
              >
                <span className="title">{item.question}</span>
                <span className="muted">
                  {item.status === 'running' ? 'Running…'
                    : item.status === 'failed' ? 'Did not finish'
                    : formatDate(item.created_at)}
                </span>
              </button>
            </li>
          ))}
        </ul>
      </aside>
    </div>
  )
}
