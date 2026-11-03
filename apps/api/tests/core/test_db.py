from askit_api.core.db import to_asyncpg_url


def test_turns_a_neon_url_into_an_asyncpg_url() -> None:
    url = to_asyncpg_url(
        "postgresql://askit_app:secret@ep-x.us-east-1.aws.neon.tech/askit"
        "?sslmode=require&channel_binding=require"
    )

    assert url.drivername == "postgresql+asyncpg"
    assert url.host == "ep-x.us-east-1.aws.neon.tech"
    assert url.password == "secret"
    assert dict(url.query) == {"ssl": "require"}


def test_keeps_a_local_url_without_ssl_options() -> None:
    url = to_asyncpg_url("postgresql://postgres:postgres@localhost:5432/askit")

    assert url.drivername == "postgresql+asyncpg"
    assert dict(url.query) == {}
