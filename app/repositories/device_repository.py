from app.models import AlertResponse, DeviceResponse, DeviceStatus


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []

    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        self._devices[device.device_id] = device.model_copy(deep=True)
        return device.model_copy(deep=True)

    def list_devices(self) -> list[DeviceResponse]:
        return [device.model_copy(deep=True) for device in self._devices.values()]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        device = self._devices.get(device_id)
        return device.model_copy(deep=True) if device is not None else None

    def get_device_by_ip(self, ip_address: str) -> DeviceResponse | None:
        device = next((item for item in self._devices.values() if str(item.ip_address) == ip_address), None)
        return device.model_copy(deep=True) if device is not None else None

    def update_device(self, device_id: str, device: DeviceResponse) -> DeviceResponse:
        del self._devices[device_id]
        self._devices[device.device_id] = device.model_copy(deep=True)
        if device_id != device.device_id:
            for alert in self._alerts:
                if alert.device_id == device_id:
                    alert.device_id = device.device_id
        return device.model_copy(deep=True)

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        self._devices[device_id].status = status
        return self._devices[device_id].model_copy(deep=True)

    def save_alert(self, alert: AlertResponse) -> None:
        self._alerts.append(alert.model_copy(deep=True))

    def list_alerts(self) -> list[AlertResponse]:
        return [alert.model_copy(deep=True) for alert in self._alerts]
