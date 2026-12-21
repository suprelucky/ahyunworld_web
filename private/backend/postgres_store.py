"""Supabase session pooler backend. No public Data API access."""
import os
from pathlib import Path
import psycopg

class Store:
    def __init__(self):
        options = {}
        if os.getenv('RENDER') == 'true':
            options = dict(sslmode='verify-full', sslrootcert=str(Path(__file__).with_name('supabase-root-2021.crt')))
        self.conn = psycopg.connect(os.environ['AHYUN_DATABASE_URL'], connect_timeout=8,
                                    prepare_threshold=None, **options)
        try:
            self.conn.execute("SET LOCAL search_path TO pg_catalog, ahyun, pg_temp")
            self.conn.execute("SET LOCAL lock_timeout TO '8s'")
            self.conn.execute("SET LOCAL statement_timeout TO '15s'")
        except Exception:
            self.close()
            raise

    def execute(self, sql, args=()):
        # Preserve the existing SQLite write transaction ordering across workers.
        if sql == 'BEGIN IMMEDIATE':
            return self.conn.execute('SELECT pg_advisory_xact_lock(761209422)')
        if sql == 'BEGIN':
            return None
        return self.conn.execute(sql.replace('?', '%s'), args)

    def __enter__(self):
        return self

    def __exit__(self, typ, value, tb):
        try:
            if typ is None:
                self.conn.commit()
            else:
                self.conn.rollback()
        finally:
            self.close()

    def close(self):
        self.conn.close()
