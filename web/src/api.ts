export type Status = 'running' | 'done' | 'failed'

export interface ResearchItem {
  id: string
  question: string
  status: Status
  created_at: string
}

export interface ResearchDetail extends ResearchItem {
  report: string | null
}

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new ApiError(0, 'Cannot reach the server. Check that it is running.')
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null)
    const message =
      typeof data?.detail === 'string'
        ? data.detail
        : response.status >= 500
          ? 'The server is not available. Check that it is running.'
          : 'That request was not accepted. Check what you typed.'
    throw new ApiError(response.status, message)
  }
  return response.status === 204 ? (undefined as T) : response.json()
}

export const api = {
  login: (password: string) => request<void>('/login', 'POST', { password }),
  logout: () => request<void>('/logout', 'POST'),
  list: () => request<ResearchItem[]>('/research'),
  get: (id: string) => request<ResearchDetail>(`/research/${id}`),
  start: (question: string) => request<ResearchDetail>('/research', 'POST', { question }),
  remove: (id: string) => request<void>(`/research/${id}`, 'DELETE'),
}
