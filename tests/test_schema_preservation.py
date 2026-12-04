from datetime import datetime, timezone

from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, Base, DeviceRow


def test_adding_user_table_preserves_existing_device_and_alert_rows(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'legacy.db'}")
    DeviceRow.__table__.create(engine)
    AlertRow.__table__.create(engine)
    with Session(engine) as session, session.begin():
        session.add(DeviceRow(
            device_id="RTR-OLD",
            name="Existing Router",
            device_type="router",
            ip_address="192.168.1.10",
            status="online",
        ))
        session.add(AlertRow(
            device_id="RTR-OLD",
            message="Existing alert",
            timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        ))

    Base.metadata.create_all(engine)

    with Session(engine) as session:
        device = session.scalar(select(DeviceRow))
        alert = session.scalar(select(AlertRow))
        assert device.name == "Existing Router"
        assert alert.message == "Existing alert"
    assert "users" in inspect(engine).get_table_names()
    engine.dispose()
