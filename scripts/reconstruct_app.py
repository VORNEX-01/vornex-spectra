from pathlib import Path

root = Path(r"F:\PROJECTS\VORNEX-SPECTRA")
source = root / "frontend" / "src" / "App.tsx"
target = root / "frontend" / "src" / "App.recovered.tsx"
lines = source.read_text(encoding="utf-8").splitlines()
start = next(i for i, line in enumerate(lines) if line.startswith(" const detectedUrl="))
tail = "\n".join(lines[start:]) + "\n"

prefix = r'''import { useEffect, useRef, useState, lazy, Suspense, type FormEvent, type ChangeEvent } from 'react'
import { apiFetch } from './api'
import { notify, type ToastKind } from './ui'
import './App.css'
import Prospects from './Prospects'
import Strategy from './Strategy'
import './Redesign.css'
import './Identity.css'
import { buildAuditMarkdown } from './auditReport'

type Message = { id: string; role: 'user' | 'assistant'; text: string; files?: string[]; model?: string }
type Model = { id: string; name: string; provider: string; group: 'recommended' | 'reasoning' | 'fast' | 'general'; capability?: string; available?: boolean; verification_status?: string }
type Conversation = { id: string; title: string; model: string }
type AuditHistoryItem = { id: string; page_title?: string; final_url?: string; submitted_url?: string; created_at: string; http_status?: number | null; status: string }

const ChatMarkdown = lazy(() => import('./ChatMarkdown'))

async function readApiJson(response: Response): Promise<any> {
  const raw = await response.text()
  try {
    return JSON.parse(raw)
  } catch {
    const type = response.headers.get('content-type') || 'unknown'
    throw new Error(`پاسخ سرور JSON معتبر نیست (HTTP ${response.status}; ${type}).`)
  }
}

const apiErrorMessage = (code: string | undefined, fallback: string) => ({
  ai_rate_limited: 'محدودیت موقت درخواست‌های Gemini فعال شده؛ کمی بعد دوباره تلاش کن.',
  ai_provider_error: 'سرویس هوش مصنوعی فعلاً پاسخ‌گو نیست؛ بررسی فنی انجام شده، اما تحلیل هوشمند کامل نشد.',
  ai_provider_not_configured: 'کلید API هوش مصنوعی تنظیم نشده.',
} as Record<string, string>)[code || ''] || code || fallback

const modelGroups = [
  { id: 'recommended', label: 'پیشنهادی' },
  { id: 'reasoning', label: 'استدلالی' },
  { id: 'fast', label: 'سریع' },
  { id: 'general', label: 'عمومی' },
]

const starter: [string, string, string][] = [
  ['⌕', 'تحلیل وب‌سایت', 'بررسی فرصت‌های تجاری، تجربه کاربری و ایرادهای فنی'],
  ['◎', 'ارزیابی مشتری بالقوه', 'شناخت شرکت و سنجش تناسب آن با خدمات VORNEX'],
  ['↗', 'پیام اختصاصی لینکدین', 'نوشتن پیام حرفه‌ای بر اساس اطلاعات واقعی مخاطب'],
  ['⌁', 'تحلیل فایل و تصویر', 'بررسی دقیق فایل‌ها، تصاویر و اسناد پیوست'],
]

function App() {
  const [workspace, setWorkspace] = useState<'chat' | 'prospects' | 'strategy'>('chat')
  const [authLoading, setAuthLoading] = useState(true)
  const [authUser, setAuthUser] = useState<string | null>(null)
  const [authError, setAuthError] = useState('')
  const [authBusy, setAuthBusy] = useState(false)
  const [loginUsername, setLoginUsername] = useState('')
  const [loginPassword, setLoginPassword] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [prompt, setPrompt] = useState('')
  const [files, setFiles] = useState<File[]>([])
  const [quickUrl, setQuickUrl] = useState('')
  const [models, setModels] = useState<Model[]>([])
  const [model, setModel] = useState('gemini-3.8-flash')
  const [modelGroup, setModelGroup] = useState('recommended')
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [current, setCurrent] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [modelOpen, setModelOpen] = useState(false)
  const [sidebar, setSidebar] = useState(false)
  const [editing, setEditing] = useState<string | null>(null)
  const [editTitle, setEditTitle] = useState('')
  const [copiedAction, setCopiedAction] = useState<string | null>(null)
  const [toast, setToast] = useState<{ message: string; kind: ToastKind } | null>(null)
  const [helpOpen, setHelpOpen] = useState(false)
  const [aiReviewBusy, setAiReviewBusy] = useState(false)
  const [auditHistoryOpen, setAuditHistoryOpen] = useState(false)
  const [auditHistory, setAuditHistory] = useState<AuditHistoryItem[]>([])
  const [auditHistoryBusy, setAuditHistoryBusy] = useState(false)
  const [selectedAuditIds, setSelectedAuditIds] = useState<string[]>([])
  const [auditDeleteBusy, setAuditDeleteBusy] = useState(false)
  const fileRef = useRef<HTMLInputElement>(null)
  const bottomRef = useRef<HTMLDivElement>(null)

  const checkSession = async () => {
    try {
      const response = await apiFetch('/api/auth/session/')
      if (!response.ok) throw new Error('بررسی نشست کاربر ناموفق بود.')
      const data = await readApiJson(response)
      setAuthUser(data.authenticated ? data.username : null)
      setAuthError('')
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : 'ارتباط با سرور برای بررسی نشست برقرار نشد.')
    } finally {
      setAuthLoading(false)
    }
  }

  const submitLogin = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (authBusy) return
    setAuthBusy(true)
    setAuthError('')
    try {
      const response = await apiFetch('/api/auth/login/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: loginUsername, password: loginPassword }),
      })
      const data = await readApiJson(response)
      if (!response.ok) {
        throw new Error(data.error === 'invalid_credentials'
          ? 'نام کاربری یا رمز عبور اشتباه است.'
          : 'ورود به SPECTRA انجام نشد.')
      }
      setLoginPassword('')
      await checkSession()
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : 'ورود ناموفق بود.')
    } finally {
      setAuthBusy(false)
    }
  }

  const signOut = async () => {
    try {
      const response = await apiFetch('/api/auth/logout/', { method: 'POST' })
      if (!response.ok) throw new Error('خروج از حساب انجام نشد.')
      setAuthUser(null)
      setWorkspace('chat')
      setMessages([])
      setCurrent(null)
      await checkSession()
      notify('از حساب کاربری خارج شدی.', 'success')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'خروج از حساب ناموفق بود.')
    }
  }

  const refresh = () => apiFetch('/api/ai/conversations/')
    .then(response => response.ok ? response.json() : null)
    .then(data => data?.items && setConversations(data.items))
    .catch(() => {})

  const copyText = async (text: string, actionId: string) => {
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(text)
      } else {
        const element = document.createElement('textarea')
        element.value = text
        element.style.position = 'fixed'
        element.style.opacity = '0'
        document.body.appendChild(element)
        element.select()
        const copied = document.execCommand('copy')
        element.remove()
        if (!copied) throw new Error('copy_failed')
      }
      setCopiedAction(actionId)
      window.setTimeout(() => setCopiedAction(value => value === actionId ? null : value), 1800)
    } catch {
      setError('کپی متن انجام نشد. متن را می‌توانی به‌صورت دستی انتخاب کنی.')
    }
  }

  useEffect(() => { void checkSession() }, [])

  useEffect(() => {
    if (!helpOpen) return
    const dialog = document.querySelector<HTMLElement>('.help-dialog')
    const previous = document.activeElement as HTMLElement | null
    const focusable = () => Array.from(dialog?.querySelectorAll<HTMLElement>(
      'button:not([disabled]),a[href],input:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])',
    ) || []).filter(element => element.offsetParent !== null)
    ;(focusable()[0] || dialog)?.focus()
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setHelpOpen(false)
        return
      }
      if (event.key !== 'Tab') return
      const items = focusable()
      if (!items.length) {
        event.preventDefault()
      } else if (event.shiftKey && document.activeElement === items[0]) {
        event.preventDefault()
        items[items.length - 1].focus()
      } else if (!event.shiftKey && document.activeElement === items[items.length - 1]) {
        event.preventDefault()
        items[0].focus()
      }
    }
    document.addEventListener('keydown', onKeyDown)
    return () => {
      document.removeEventListener('keydown', onKeyDown)
      if (previous?.isConnected) previous.focus()
    }
  }, [helpOpen])

  useEffect(() => {
    const onToast = (event: Event) => {
      const detail = (event as CustomEvent<{ message: string; kind?: ToastKind }>).detail
      if (!detail?.message) return
      setToast({ message: detail.message, kind: detail.kind || 'success' })
      window.setTimeout(() => setToast(value => value?.message === detail.message ? null : value), 3600)
    }
    window.addEventListener('spectra:toast', onToast)
    return () => window.removeEventListener('spectra:toast', onToast)
  }, [])

  useEffect(() => {
    if (error) notify(error, 'error')
  }, [error])

  useEffect(() => {
    apiFetch('/api/ai/models/')
      .then(response => response.ok ? response.json() : null)
      .then(data => {
        if (Array.isArray(data?.models)) setModels(data.models)
        if (data?.default_model) setModel(data.default_model)
      })
      .catch(() => {})
    refresh()
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, busy])

  useEffect(() => {
    if (models.length && !models.some(item => item.id === model && item.available !== false)) {
      setModel(models.find(item => item.group === 'recommended')?.id || models[0].id)
    }
  }, [models, model])

  const newChat = () => {
    setWorkspace('chat')
    setMessages([])
    setCurrent(null)
    setError('')
    setFiles([])
    setModelOpen(false)
    setSidebar(false)
  }

  const openChat = async (id: string) => {
    setModelOpen(false)
    setError('')
    try {
      const response = await apiFetch('/api/ai/conversations/' + id + '/')
      const data = await readApiJson(response)
      if (!response.ok) throw new Error('گفت‌وگو بارگذاری نشد.')
      setCurrent(data.id)
      setMessages(data.messages)
      setModel(data.model || 'gemini-3.8-flash')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'بارگذاری گفت‌وگو ناموفق بود.')
    }
  }

  const rename = async (id: string) => {
    if (!editTitle.trim()) return
    try {
      const response = await apiFetch('/api/ai/conversations/' + id + '/', {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: editTitle.trim() }),
      })
      if (!response.ok) throw new Error('تغییر عنوان گفت‌وگو انجام نشد.')
      setEditing(null)
      refresh()
      notify('عنوان گفت‌وگو به‌روزرسانی شد.')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'تغییر عنوان ناموفق بود.')
    }
  }

  const remove = async (id: string) => {
    if (!window.confirm('این گفت‌وگو و پیام‌های آن حذف شود؟')) return
    try {
      const response = await apiFetch('/api/ai/conversations/' + id + '/', { method: 'DELETE' })
      if (!response.ok) throw new Error('حذف گفت‌وگو انجام نشد.')
      if (current === id) newChat()
      refresh()
      notify('گفت‌وگو حذف شد.')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'حذف گفت‌وگو ناموفق بود.')
    }
  }

  const addFiles = (event: ChangeEvent<HTMLInputElement>) => {
    const selected = Array.from(event.target.files || [])
    const accepted = selected.filter(file => file.size <= 12 * 1024 * 1024)
    if (accepted.length !== selected.length) setError('فایل‌های بزرگ‌تر از ۱۲ مگابایت پذیرفته نمی‌شوند.')
    setFiles(value => value.concat(accepted).slice(0, 5))
    event.target.value = ''
  }

  const send = async (event?: FormEvent<HTMLFormElement>) => {
    event?.preventDefault()
    if (busy || (!prompt.trim() && !files.length)) return
    if (!models.some(item => item.id === model && item.available !== false)) {
      setError('مدل انتخاب‌شده در حال حاضر در دسترس نیست.')
      return
    }
    const text = prompt.trim() || 'فایل‌های پیوست‌شده را تحلیل کن.'
    const selectedFiles = [...files]
    setMessages(value => [...value, {
      id: crypto.randomUUID(), role: 'user', text,
      files: selectedFiles.map(file => file.name),
    }])
    setPrompt('')
    setFiles([])
    setError('')
    setBusy(true)

    const form = new FormData()
    form.append('prompt', text)
    form.append('model', model)
    form.append('stream', '1')
    if (current) form.append('conversation_id', current)
    selectedFiles.forEach(file => form.append('files', file))
    const streamId = crypto.randomUUID()

    try {
      const response = await apiFetch('/api/ai/chat/stream/', { method: 'POST', body: form })
      const contentType = response.headers.get('content-type') || ''
      if (!response.ok) {
        let message = 'درخواست ناموفق بود.'
        try {
          const data = await readApiJson(response)
          message = data.detail || data.error || message
        } catch {}
        throw new Error(message)
      }

      if (contentType.includes('text/event-stream') && response.body) {
        setMessages(value => [...value, { id: streamId, role: 'assistant', text: '', model }])
        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let buffer = ''
        let streamed = ''
        let completed = false
        const consume = (frame: string) => {
          const line = frame.split('\n').find(item => item.startsWith('data:'))
          if (!line) return
          const eventData = JSON.parse(line.slice(5).trim())
          if (eventData.type === 'delta') {
            streamed += eventData.text || ''
            setMessages(value => value.map(message => message.id === streamId ? { ...message, text: streamed } : message))
          } else if (eventData.type === 'done') {
            completed = true
            setCurrent(eventData.conversation_id)
            setModel(eventData.model || model)
            refresh()
          } else if (eventData.type === 'error') {
            if (eventData.conversation_id) {
              setCurrent(eventData.conversation_id)
              refresh()
            }
            throw new Error(eventData.message || 'پاسخ هوش مصنوعی با خطا متوقف شد.')
          }
        }

        while (true) {
          const { value, done } = await reader.read()
          buffer += decoder.decode(value || new Uint8Array(), { stream: !done })
          let boundary: number
          while ((boundary = buffer.indexOf('\n\n')) >= 0) {
            const frame = buffer.slice(0, boundary)
            buffer = buffer.slice(boundary + 2)
            if (frame.trim()) consume(frame)
          }
          if (done) break
        }
        if (buffer.trim()) consume(buffer)
        if (!completed) throw new Error('پاسخ جریانی پیش از تکمیل متوقف شد.')
      } else {
        const data = await readApiJson(response)
        setCurrent(data.conversation_id)
        setModel(data.model || model)
        setMessages(value => [...value, { id: streamId, role: 'assistant', text: data.text, model: data.model }])
        refresh()
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'ارسال پیام با خطا مواجه شد.')
      setMessages(value => value.filter(message => message.id !== streamId || message.text))
      void apiFetch('/api/ai/models/')
        .then(response => response.ok ? readApiJson(response) : null)
        .then(data => {
          if (Array.isArray(data?.models)) setModels(data.models)
          if (data?.default_model) setModel(data.default_model)
        })
        .catch(() => {})
    } finally {
      setBusy(false)
    }
  }

'''
target.write_text(prefix + tail, encoding="utf-8")
print(f"Created {target} ({target.stat().st_size} bytes); retained {len(lines)-start} original JSX-tail lines.")
