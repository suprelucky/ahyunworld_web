"""Supabase session pooler backend. No public Data API access."""
import os
from pathlib import Path
import psycopg

from psycopg_pool import ConnectionPool

options = dict(connect_timeout=8, prepare_threshold=None)
if os.getenv('RENDER') == 'true':
    options.update(sslmode='verify-full', sslrootcert=str(Path(__file__).with_name('supabase-root-2021.crt')))

pool = ConnectionPool(os.environ['AHYUN_DATABASE_URL'], kwargs=options,
                      min_size=1, max_size=4, max_idle=60, timeout=10,
                      check=ConnectionPool.check_connection, open=False)
pool.open()


class Store:
    def __init__(self):
        self.conn = pool.getconn()
        try:
            self.conn.execute("""SET LOCAL search_path TO pg_catalog, ahyun, pg_temp;
                                 SET LOCAL lock_timeout TO '8s';
                                 SET LOCAL statement_timeout TO '15s'""")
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
        # Both the transaction context and closing() can release the same store.
        conn, self.conn = self.conn, None
        if conn is None:
            return
        try:
            if not conn.closed and conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
                conn.rollback()
        finally:
            pool.putconn(conn)
