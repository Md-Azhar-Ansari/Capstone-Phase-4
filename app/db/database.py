from collections.abc import Iterator

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    pass


engine = create_engine(
    "sqlite:///./netpulse.db", connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine)


def initialize_schema() -> None:
    """Create missing tables and safely add the unique device-IP index."""
    from app.db import models

    models.Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        duplicate_ips = session.scalars(
            select(models.DeviceRow.ip_address)
            .group_by(models.DeviceRow.ip_address)
            .having(func.count(models.DeviceRow.device_id) > 1)
            .limit(5)
        ).all()
    if duplicate_ips:
        values = ", ".join(duplicate_ips)
        raise RuntimeError(
            "Cannot enforce unique device IP addresses until existing duplicates "
            f"are resolved: {values}"
        )

    for index in models.DeviceRow.__table__.indexes:
        if index.name == "uq_devices_ip_address":
            index.create(bind=engine, checkfirst=True)


def get_session() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except BaseException:
        session.rollback()
        raise
    finally:
        session.close()
