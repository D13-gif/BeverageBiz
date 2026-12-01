from sqlalchemy import create_engine

from app.database import normalize_database_url


def test_supabase_transaction_pooler_url_uses_psycopg2():
    database_url = (
        "postgresql://postgres.projectref:fake%3Apassword@"
        "aws-0-us-east-1.pooler.supabase.com:6543/postgres?sslmode=require"
    )
    normalized_url = normalize_database_url(database_url)

    assert normalized_url == (
        "postgresql+psycopg2://postgres.projectref:fake%3Apassword@"
        "aws-0-us-east-1.pooler.supabase.com:6543/postgres?sslmode=require"
    )

    engine = create_engine(normalized_url)
    try:
        assert engine.dialect.name == "postgresql"
        assert engine.dialect.driver == "psycopg2"
        assert engine.url.host == "aws-0-us-east-1.pooler.supabase.com"
        assert engine.url.port == 6543
        assert engine.url.database == "postgres"
    finally:
        engine.dispose()


def test_psycopg_scheme_is_normalized_and_other_schemes_are_unchanged():
    assert normalize_database_url(
        "postgresql+psycopg://user:password@host:6543/postgres"
    ) == "postgresql+psycopg2://user:password@host:6543/postgres"
    assert normalize_database_url(
        "postgresql+psycopg2://user:password@host:6543/postgres"
    ) == "postgresql+psycopg2://user:password@host:6543/postgres"
    assert normalize_database_url("sqlite:///./beveragebiz.db") == (
        "sqlite:///./beveragebiz.db"
    )
