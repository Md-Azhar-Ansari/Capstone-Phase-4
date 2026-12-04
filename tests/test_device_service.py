import asyncio
from datetime import timedelta

import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceIpAddressAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)
from app.services.probe import simulate_device_probe


@pytest.fixture
def service() -> DeviceService:
    return DeviceService(InMemoryDeviceRepository())


@pytest.fixture
def device() -> DeviceCreate:
    return DeviceCreate(
        device_id="RTR-101",
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
    )


def test_registration_and_lookup(service: DeviceService, device: DeviceCreate) -> None:
    registered = service.register(device)
    assert registered.status == "online"
    assert service.get(device.device_id) == registered
    assert service.list() == [registered]


def test_duplicate_registration(service: DeviceService, device: DeviceCreate) -> None:
    service.register(device)
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(device)


def test_duplicate_ip_registration_is_rejected(service: DeviceService, device: DeviceCreate) -> None:
    service.register(device)
    duplicate_ip = device.model_copy(update={"device_id": "RTR-102", "name": "Other Router"})
    with pytest.raises(DeviceIpAddressAlreadyExistsError):
        service.register(duplicate_ip)
    assert len(service.list()) == 1


def test_edit_details_and_change_device_id(service: DeviceService, device: DeviceCreate) -> None:
    service.register(device)
    revised = device.model_copy(update={
        "device_id": "RTR-201", "name": "Updated Router", "ip_address": "192.168.10.2",
        "status": "offline",
    })
    result = service.update_device(device.device_id, revised)
    assert result.device_id == revised.device_id
    assert result.name == revised.name
    assert result.device_type == revised.device_type
    assert str(result.ip_address) == str(revised.ip_address)
    assert result.status == revised.status
    assert service.get("RTR-201") == result
    with pytest.raises(DeviceNotFoundError):
        service.get(device.device_id)
    assert service.list_alerts()[0].device_id == "RTR-201"


def test_edit_rejects_duplicate_device_id_and_ip(service: DeviceService, device: DeviceCreate) -> None:
    service.register(device)
    other = device.model_copy(update={"device_id": "RTR-102", "ip_address": "192.168.10.2"})
    service.register(other)
    with pytest.raises(DeviceAlreadyExistsError):
        service.update_device(device.device_id, other)
    duplicate_ip = device.model_copy(update={"device_id": "RTR-101", "ip_address": str(other.ip_address)})
    with pytest.raises(DeviceIpAddressAlreadyExistsError):
        service.update_device(device.device_id, duplicate_ip)


def test_missing_device(service: DeviceService) -> None:
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", "offline")


def test_initial_offline_registration_has_no_alert(
    service: DeviceService, device: DeviceCreate
) -> None:
    device.status = "offline"
    service.register(device)
    assert service.list_alerts() == []


def test_offline_transition_and_repeated_update(
    service: DeviceService, device: DeviceCreate
) -> None:
    service.register(device)
    assert service.update_status(device.device_id, "offline").status == "offline"
    alerts = service.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == device.device_id
    assert alerts[0].timestamp.utcoffset() == timedelta(0)
    service.update_status(device.device_id, "offline")
    assert len(service.list_alerts()) == 1
    service.update_status(device.device_id, "online")
    service.update_status(device.device_id, "offline")
    assert len(service.list_alerts()) == 2


def test_repository_returns_copies(service: DeviceService, device: DeviceCreate) -> None:
    registered = service.register(device)
    registered.status = "offline"
    assert service.get(device.device_id).status == "online"
    listed = service.list()
    listed[0].name = "Changed"
    assert service.get(device.device_id).name == "Branch Router"
    service.update_status(device.device_id, "offline")
    alerts = service.list_alerts()
    alerts[0].message = "Changed"
    assert service.list_alerts()[0].message != "Changed"


def test_empty_summary(service: DeviceService) -> None:
    assert service.get_device_summary().model_dump() == {
        "total_devices": 0,
        "online_count": 0,
        "offline_count": 0,
        "device_types": [],
    }


def test_populated_summary(service: DeviceService, device: DeviceCreate) -> None:
    service.register(device)
    service.register(device.model_copy(update={
        "device_id": "SW-102", "device_type": "switch", "ip_address": "192.168.10.2"
    }))
    service.register(device.model_copy(update={"device_id": "RTR-103", "ip_address": "192.168.10.3"}))
    service.update_status("RTR-101", "offline")
    assert service.get_device_summary().model_dump() == {
        "total_devices": 3,
        "online_count": 2,
        "offline_count": 1,
        "device_types": ["router", "switch"],
    }


def test_simulated_probe() -> None:
    assert asyncio.run(simulate_device_probe("RTR-101")) == {
        "device_id": "RTR-101",
        "reachable": True,
        "simulated": True,
    }
