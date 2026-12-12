import sqlite3
import pytest

from app.database import db


@pytest.fixture
def cache_db(tmp_path, monkeypatch):
    # Create an isolated temporary database
    test_database = tmp_path / "test_gitscope.db"

    # Redirect database operations to the temporary database
    monkeypatch.setattr(db, "DATABASE_PATH", test_database)

    # Create cache tables
    db.create_cache_tables()

    return test_database


def test_save_and_get_profile(cache_db):
    profile = {
        "login": "torvalds",
        "name": "Linus Torvalds",
        "public_repos": 5
    }

    db.save_profile_cache("torvalds", profile)

    cached_profile = db.get_cached_profile("torvalds")

    assert cached_profile == profile


def test_save_and_get_repositories(cache_db):
    repositories = [
        {
            "name": "linux",
            "language": "C",
            "stars": 100
        }
    ]

    db.save_repository_cache("torvalds", repositories)

    cached_repositories = db.get_cached_repositories("torvalds")

    assert cached_repositories == repositories


def test_profile_cache_expiration(cache_db):
    profile = {
        "login": "torvalds",
        "name": "Linus Torvalds"
    }

    db.save_profile_cache("torvalds", profile)

    connection = sqlite3.connect(cache_db)

    connection.execute("""
        UPDATE profile_cache
        SET cached_at = datetime('now', '-20 minutes')
        WHERE username = ?
    """, ("torvalds",))

    connection.commit()
    connection.close()

    assert db.get_cached_profile("torvalds") is None


def test_repository_cache_expiration(cache_db):
    repositories = [
        {
            "name": "linux",
            "language": "C"
        }
    ]

    db.save_repository_cache("torvalds", repositories)

    connection = sqlite3.connect(cache_db)

    connection.execute("""
        UPDATE repository_cache
        SET cached_at = datetime('now', '-20 minutes')
        WHERE username = ?
    """, ("torvalds",))

    connection.commit()
    connection.close()

    assert db.get_cached_repositories("torvalds") is None