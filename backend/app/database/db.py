import sqlite3
from pathlib import Path
import json
from contextlib import closing


# Locate the project root directory
BASE_DIR = Path(__file__).resolve().parents[3]

# Database file location
DATABASE_PATH = BASE_DIR / "gitscope.db"


def get_db_connection():
    """
    Create and return a SQLite database connection.
    """

    connection = sqlite3.connect(DATABASE_PATH)

    # Return database rows as dictionary-like objects
    connection.row_factory = sqlite3.Row

    return connection

def create_cache_tables():
    """
    Create profile and repository cache tables.
    """

    with closing(get_db_connection()) as connection:

        cursor = connection.cursor()

        # Profile cache table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS profile_cache (
                username TEXT PRIMARY KEY,
                profile_data TEXT NOT NULL,
                cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Repository cache table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS repository_cache (
                username TEXT PRIMARY KEY,
                repository_data TEXT NOT NULL,
                cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    print("Cache tables created successfully!")

def cleanup_expired_cache():
    """
    Remove expired profile and repository cache entries.
    """

    with closing(get_db_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM profile_cache
            WHERE cached_at < datetime('now', '-10 minutes')
        """)

        cursor.execute("""
            DELETE FROM repository_cache
            WHERE cached_at < datetime('now', '-10 minutes')
        """)

        connection.commit()

    print("Expired cache entries cleaned successfully!")

# Retrieve cached profile
def get_cached_profile(username: str):

    with closing(get_db_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT profile_data
            FROM profile_cache
            WHERE username = ?
            AND cached_at >= datetime('now', '-10 minutes')
        """, (username,))

        result = cursor.fetchone()

    if result:
        try:
            return json.loads(result["profile_data"])
        except json.JSONDecodeError:
            return None

    return None


# Save profile to cache
def save_profile_cache(username: str, profile_data: dict):

    with closing(get_db_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO profile_cache
            (username, profile_data, cached_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        """, (username, json.dumps(profile_data)))

        connection.commit()


# Retrieve cached repositories
def get_cached_repositories(username: str):

    with closing(get_db_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT repository_data
            FROM repository_cache
            WHERE username = ?
            AND cached_at >= datetime('now', '-10 minutes')
        """, (username,))

        result = cursor.fetchone()

    if result:
        try:
            return json.loads(result["repository_data"])
        except json.JSONDecodeError:
            return None

    return None


# Save repositories to cache
def save_repository_cache(username: str, repository_data: list):

    with closing(get_db_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO repository_cache
            (username, repository_data, cached_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        """, (username, json.dumps(repository_data)))

        connection.commit()

if __name__ == "__main__":

    create_cache_tables()

    sample_profile = {
        "login": "torvalds",
        "name": "Linus Torvalds",
        "public_repos": 5
    }

    sample_repositories = [
        {
            "name": "linux",
            "language": "C",
            "stars": 100
        }
    ]

    save_profile_cache("torvalds", sample_profile)
    save_repository_cache("torvalds", sample_repositories)

    print("Cached Profile:")
    print(get_cached_profile("torvalds"))

    print("\nCached Repositories:")
    print(get_cached_repositories("torvalds"))