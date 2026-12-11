"""Shared connection settings; all original page managers use this module."""
import os
from pathlib import Path
from contextlib import contextmanager
from dotenv import load_dotenv
import mysql.connector
ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / '.env')

def connect():
    return mysql.connector.connect(host=os.getenv('DB_HOST','127.0.0.1'), port=int(os.getenv('DB_PORT','3306')), user=os.getenv('DB_USER','root'), password=os.getenv('DB_PASSWORD',''), database=os.getenv('DB_NAME','whatsapp_sender_v2'), connection_timeout=5)

@contextmanager
def cursor(dictionary=False):
    conn = connect()
    cur = None
    try:
        cur = conn.cursor(dictionary=dictionary)
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        if cur is not None: cur.close()
        conn.close()

def query(sql, params=()):
    with cursor(True) as cur:
        cur.execute(sql, params)
        return cur.fetchall()
