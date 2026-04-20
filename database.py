import psycopg2
import psycopg2.extras
from contextlib import contextmanager
from config import Config


def get_connection():
    """Create a new database connection."""
    return psycopg2.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        dbname=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        cursor_factory=psycopg2.extras.RealDictCursor,
    )


@contextmanager
def db_cursor(commit: bool = False):
    """
    Context manager that yields a cursor.
    Automatically commits or rolls back, then closes the connection.

    Usage:
        with db_cursor(commit=True) as cur:
            cur.execute(...)
    """
    conn = get_connection()
    cur  = conn.cursor()
    try:
        yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def init_db():
    """
    Create tables and seed the default user if they don't exist.
    Called once at application startup.
    """
    import bcrypt
    from config import Config

    schema = """
    CREATE TABLE IF NOT EXISTS users (
        id          SERIAL PRIMARY KEY,
        username    VARCHAR(50) UNIQUE NOT NULL,
        password    VARCHAR(255) NOT NULL,
        created_at  TIMESTAMP DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS recommendations (
        id               SERIAL PRIMARY KEY,
        user_id          INTEGER REFERENCES users(id) ON DELETE CASCADE,
        mood             VARCHAR(100) NOT NULL,
        exercise         TEXT NOT NULL,
        activities       TEXT NOT NULL,
        ai_raw_response  TEXT,
        notes            VARCHAR(500),
        created_at       TIMESTAMP DEFAULT NOW(),
        updated_at       TIMESTAMP DEFAULT NOW()
    );

    CREATE OR REPLACE FUNCTION update_updated_at()
    RETURNS TRIGGER AS $$
    BEGIN
        NEW.updated_at = NOW();
        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql;

    DROP TRIGGER IF EXISTS set_updated_at ON recommendations;
    CREATE TRIGGER set_updated_at
        BEFORE UPDATE ON recommendations
        FOR EACH ROW EXECUTE FUNCTION update_updated_at();
    """

    with db_cursor(commit=True) as cur:
        cur.execute(schema)

        # Seed default user
        hashed = bcrypt.hashpw(
            Config.DEFAULT_PASSWORD.encode(),
            bcrypt.gensalt()
        ).decode()

        cur.execute(
            """
            INSERT INTO users (username, password)
            VALUES (%s, %s)
            ON CONFLICT (username) DO NOTHING
            """,
            (Config.DEFAULT_USERNAME, hashed),
        )

    print("[DB] Schema initialized and default user seeded.")
