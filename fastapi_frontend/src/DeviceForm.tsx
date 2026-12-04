import { useEffect, useRef, useState, type FormEvent } from 'react'
import { X } from 'lucide-react'
import { editDevice, registerDevice, type Device, type DeviceType } from './api'

type Props = {
  onClose: () => void
  onSuccess: (name: string) => void
  device?: Device
}

const ipv4Pattern = '(25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])(\\.(25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])){3}'

export default function DeviceForm({ onClose, onSuccess, device }: Props) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [deviceId, setDeviceId] = useState(device?.device_id ?? '')
  const [name, setName] = useState(device?.name ?? '')
  const [deviceType, setDeviceType] = useState<DeviceType>(device?.device_type ?? 'router')
  const [ipAddress, setIpAddress] = useState(device?.ip_address ?? '')

  useEffect(() => {
    dialogRef.current?.showModal()
  }, [])

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (submitting) return
    setError('')
    setSubmitting(true)
    try {
      const payload: Device = {
        device_id: deviceId.trim(),
        name: name.trim(),
        device_type: deviceType,
        ip_address: ipAddress.trim(),
        status: device?.status ?? 'online',
      }
      const saved = device ? await editDevice(device.device_id, payload) : await registerDevice(payload)
      onSuccess(saved.name)
    } catch (failure) {
      setError(failure instanceof TypeError
        ? 'Cannot connect to the API. Please try again.'
        : failure instanceof Error ? failure.message : 'Could not register the device.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <dialog ref={dialogRef} className="device-dialog" aria-labelledby="form-title" onCancel={(event) => { event.preventDefault(); if (!submitting) onClose() }}>
      <div className="dialog-heading">
          <div><div className="section-label">DEVICE INVENTORY</div><h2 id="form-title">{device ? 'Edit device' : 'Add device'}</h2></div>
        <button type="button" className="icon-button" onClick={onClose} disabled={submitting} aria-label="Close form" title="Close"><X size={19} /></button>
      </div>
      <form onSubmit={handleSubmit}>
        <label>Device ID<input name="device_id" maxLength={64} pattern="[A-Za-z0-9_-]{1,64}" title="Use letters, numbers, hyphens or underscores" required autoFocus value={deviceId} onChange={(event) => setDeviceId(event.target.value)} placeholder="e.g. RTR-101" /></label>
        <label>Device name<input name="name" maxLength={100} required value={name} onChange={(event) => setName(event.target.value)} placeholder="e.g. Branch Router" /></label>
        <label>Device type<select name="device_type" value={deviceType} onChange={(event) => setDeviceType(event.target.value as DeviceType)} required><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select></label>
        <label>IP address<input name="ip_address" required inputMode="decimal" pattern={ipv4Pattern} title="Enter a valid IPv4 address" placeholder="e.g. 192.168.10.1" value={ipAddress} onChange={(event) => setIpAddress(event.target.value)} /></label>
        {error && <div className="form-error" role="alert">{error}</div>}
        <div className="form-actions"><button type="button" className="refresh-button" onClick={onClose} disabled={submitting}>Cancel</button><button type="submit" className="primary-button" disabled={submitting}>{submitting ? 'Saving...' : device ? 'Save changes' : 'Add device'}</button></div>
      </form>
    </dialog>
  )
}
