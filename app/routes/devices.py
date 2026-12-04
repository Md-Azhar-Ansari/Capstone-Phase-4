from fastapi import APIRouter, Depends, Query, status
import structlog

from app.auth import AdminUser, CurrentUser
from app.db.dependencies import get_device_service
from app.logging_config import safe_device_id
from app.models import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceStatus,
    DeviceSummary,
    DeviceType,
    ProbeResponse,
    StatusUpdate,
)
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe


router = APIRouter()
logger = structlog.get_logger("netpulse.routes")


def require_device(
    device_id: str, device_service: DeviceService = Depends(get_device_service)
) -> None:
    device_service.get(device_id)


@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Device ID already exists"}},
)
def register_device(
    device: DeviceCreate,
    _admin: AdminUser,
    device_service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    logger.info("device_registration_requested", device_id=safe_device_id(device.device_id))
    return device_service.register(device)


@router.put(
    "/devices/{device_id}", response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}, 409: {"description": "Device ID or IP address already exists"}},
)
def edit_device(
    device_id: str, device: DeviceCreate, _admin: AdminUser,
    device_service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    return device_service.update_device(device_id, device)


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(
    _current_user: CurrentUser,
    device_service: DeviceService = Depends(get_device_service),
    status: DeviceStatus | None = None,
    device_type: DeviceType | None = None,
    search: str | None = None,
    limit: int | None = Query(default=None, ge=1, le=100),
    offset: int | None = Query(default=None, ge=0),
) -> list[DeviceResponse]:
    return device_service.list(status, device_type, search, limit, offset)


@router.get("/devices/summary", response_model=DeviceSummary)
def get_device_summary(
    _current_user: CurrentUser,
    device_service: DeviceService = Depends(get_device_service),
) -> DeviceSummary:
    return device_service.get_device_summary()


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
)
def get_device(
    device_id: str,
    _current_user: CurrentUser,
    device_service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    return device_service.get(device_id)


@router.get(
    "/devices/{device_id}/probe",
    response_model=ProbeResponse,
    responses={404: {"description": "Device not found"}},
)
async def probe_device(
    device_id: str,
    _current_user: CurrentUser,
    _device: None = Depends(require_device),
) -> dict[str, str | bool]:
    return await simulate_device_probe(device_id)


@router.patch(
    "/devices/{device_id}/status",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
)
def update_device_status(
    device_id: str,
    update: StatusUpdate,
    _admin: AdminUser,
    device_service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    return device_service.update_status(device_id, update.status)


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(
    _current_user: CurrentUser,
    device_service: DeviceService = Depends(get_device_service),
) -> list[AlertResponse]:
    return device_service.list_alerts()


@router.get("/health", response_model=dict[str, str])
def health() -> dict[str, str]:
    return {"status": "ok"}
