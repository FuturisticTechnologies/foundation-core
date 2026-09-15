"""Sign-in against the seeded local administrator."""
from __future__ import annotations

import pytest
from app.core.config import get_settings
from app.models import Base
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError


def _users_table_available() -> bool:
    settings = get_settings()
    engine_kwargs: dict[str, object] = {"future": True}
    if settings.database_url_sync.startswith("postgresql"):
        engine_kwargs["connect_args"] = {"connect_timeout": 1}

    engine = create_engine(settings.database_url_sync, **engine_kwargs)
    try:
        if settings.database_url_sync.startswith("sqlite"):
            Base.metadata.create_all(engine)
        with engine.connect() as connection:
            connection.execute(text("SELECT 1 FROM users LIMIT 1"))
    except SQLAlchemyError:
        return False
    finally:
        engine.dispose()
    return True


pytestmark = pytest.mark.skipif(
    not _users_table_available(),
    reason="M1 users table is not available",
)


def test_login_does_not_depend_on_the_case_of_the_email(client: TestClient) -> None:
    settings = get_settings()
    local, _, domain = settings.local_admin_email.partition("@")

    for typed in (
        settings.local_admin_email,
        settings.local_admin_email.upper(),
        f"{local.capitalize()}@{domain}",
    ):
        response = client.post(
            "/api/v1/auth/login",
            json={"email": typed, "password": settings.local_admin_password},
        )
        assert response.status_code == 200, (typed, response.text)


def test_login_with_a_differently_cased_email_still_checks_the_password(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": get_settings().local_admin_email.upper(),
            "password": "not-the-password",
        },
    )
    assert response.status_code == 401
