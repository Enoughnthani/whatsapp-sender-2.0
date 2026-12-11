"""Create missing tables without dropping or altering existing records."""
import os
import mysql.connector
from database import ROOT


def main():
    conn = mysql.connector.connect(host=os.getenv('DB_HOST','127.0.0.1'),port=int(os.getenv('DB_PORT','3306')),user=os.getenv('DB_USER','root'),password=os.getenv('DB_PASSWORD',''),connection_timeout=5)
    try:
        cur=conn.cursor()
        schema=(ROOT/'schema.sql').read_text(encoding='utf-8')
        db=os.getenv('DB_NAME','whatsapp_sender_v2')
        if not db.replace('_','').isalnum(): raise ValueError('Invalid database name.')
        for statement in schema.replace('whatsapp_sender_v2',db).split(';'):
            if statement.strip(): cur.execute(statement)
        cur.execute('SHOW TABLES')
        print('Database tables:',', '.join(r[0] for r in cur.fetchall()))
        conn.commit()
        cur.close()
    finally: conn.close()

if __name__=='__main__': main()
