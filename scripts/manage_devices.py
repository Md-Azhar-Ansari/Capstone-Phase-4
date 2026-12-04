"""List, add, and edit devices in the local NetPulse SQLite database."""

import argparse
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import database
from app.models import DeviceCreate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceIpAddressAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Manage NetPulse devices from the terminal")
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List all registered devices")

    add = commands.add_parser("add", help="Register a device")
    _add_device_fields(add, required=True)

    edit = commands.add_parser("edit", help="Edit an existing device")
    edit.add_argument("device_id", help="Current device ID")
    edit.add_argument("--new-id", dest="new_id", help="Replacement device ID")
    edit.add_argument("--name")
    edit.add_argument("--device-type", choices=("router", "switch", "server"))
    edit.add_argument("--ip-address")
    edit.add_argument("--status", choices=("online", "offline"))
    return cli


def _add_device_fields(command: argparse.ArgumentParser, *, required: bool) -> None:
    command.add_argument("--device-id", required=required)
    command.add_argument("--name", required=required)
    command.add_argument("--device-type", choices=("router", "switch", "server"), required=required)
    command.add_argument("--ip-address", required=required)
    command.add_argument("--status", choices=("online", "offline"), default="online")


def main() -> int:
    args = parser().parse_args()
    database.initialize_schema()
    with database.SessionLocal() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        try:
            if args.command == "list":
                for device in service.list():
                    print(f"{device.device_id}\t{device.name}\t{device.device_type}\t{device.ip_address}\t{device.status}")
                return 0
            if args.command == "add":
                device = DeviceCreate(
                    device_id=args.device_id,
                    name=args.name,
                    device_type=args.device_type,
                    ip_address=args.ip_address,
                    status=args.status,
                )
                result = service.register(device)
                session.commit()
                print(f"Added {result.device_id} ({result.ip_address})")
                return 0

            current = service.get(args.device_id)
            device = DeviceCreate(
                device_id=args.new_id or current.device_id,
                name=args.name or current.name,
                device_type=args.device_type or current.device_type,
                ip_address=args.ip_address or str(current.ip_address),
                status=args.status or current.status,
            )
            result = service.update_device(args.device_id, device)
            session.commit()
            print(f"Updated {result.device_id}: {result.name}, {result.device_type}, {result.ip_address}, {result.status}")
            return 0
        except (DeviceAlreadyExistsError, DeviceIpAddressAlreadyExistsError, DeviceNotFoundError, ValueError) as error:
            session.rollback()
            print(f"Error: {error}", file=sys.stderr)
            return 2


if __name__ == "__main__":
    raise SystemExit(main())
