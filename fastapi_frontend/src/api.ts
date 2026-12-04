export type DeviceType = 'router' | 'switch' | 'server'
export type DeviceStatus = 'online' | 'offline'
export type UserRole = 'admin' | 'viewer'

export type Device = {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
}

export type NewDevice = Omit<Device, 'status'>
export type Alert = { device_id: string; message: string; timestamp: string }
export type AuthUser = {
  id: number
  username: string
  role: UserRole
  is_active: boolean
  created_at: string
}

let accessToken: string | null = null
let onUnauthorized: () => void = () => undefined

export function setAccessToken(token: string | null) {
  accessToken = token
}

export function setUnauthorizedHandler(handler: () => void) {
  onUnauthorized = handler
}

async function apiFetch(path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers)
  if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`)
  const response = await fetch(path, { ...init, headers })
  if (response.status === 401 && accessToken) {
    accessToken = null
    onUnauthorized()
  }
  return response
}

async function errorDetail(response: Response, fallback: string): Promise<string> {
  if (response.status === 403) return 'Your account does not have permission to do that.'
  if (response.status === 422) return 'Check the submitted device details.'
  const body = await response.json().catch(() => null) as { detail?: unknown } | null
  return typeof body?.detail === 'string' ? body.detail : fallback
}

export async function login(username: string, password: string): Promise<string> {
  const response = await fetch('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
  if (!response.ok) {
    if (response.status === 401) throw new Error('Invalid username or password.')
    throw new Error('Unable to sign in. Please try again.')
  }
  const result = await response.json() as { access_token: string; token_type: string }
  return result.access_token
}

export async function getCurrentUser(): Promise<AuthUser> {
  const response = await apiFetch('/auth/me')
  if (!response.ok) throw new Error('Could not load your account.')
  return response.json() as Promise<AuthUser>
}

export async function listDevices(signal: AbortSignal, search = ''): Promise<Device[]> {
  const params = new URLSearchParams()
  if (search.trim()) params.set('search', search.trim())
  const query = params.toString()
  const response = await apiFetch(query ? `/devices?${query}` : '/devices', { signal })
  if (!response.ok) throw new Error('Unable to load devices.')
  const devices: Device[] = await response.json()
  if (!Array.isArray(devices)) throw new Error('Invalid device list.')
  return devices
}

export async function registerDevice(device: NewDevice): Promise<Device> {
  const response = await apiFetch('/devices', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(device),
  })
  if (!response.ok) throw new Error(await errorDetail(response, 'Could not register the device.'))
  return response.json() as Promise<Device>
}

export async function editDevice(deviceId: string, device: Device): Promise<Device> {
  const response = await apiFetch(`/devices/${encodeURIComponent(deviceId)}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(device),
  })
  if (!response.ok) throw new Error(await errorDetail(response, 'Could not save device changes.'))
  return response.json() as Promise<Device>
}

export async function listAlerts(signal: AbortSignal): Promise<Alert[]> {
  const response = await apiFetch('/alerts', { signal })
  if (!response.ok) throw new Error('Could not load alerts.')
  return response.json() as Promise<Alert[]>
}

export async function updateStatus(deviceId: string, status: DeviceStatus): Promise<void> {
  const response = await apiFetch(`/devices/${encodeURIComponent(deviceId)}/status`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ status }),
  })
  if (!response.ok) throw new Error(await errorDetail(response, 'Could not change status.'))
}

export async function probeDevice(deviceId: string): Promise<void> {
  const response = await apiFetch(`/devices/${encodeURIComponent(deviceId)}/probe`)
  if (!response.ok) throw new Error('Could not run the simulated probe.')
}
