import json
from uuid import uuid4
from datetime import datetime
from database import cursor, query

class DBManager:
    def save_campaign(self, messages, scheduled_at=None):
        campaign_id = str(uuid4())
        with cursor() as cur:
            for contact, message, attachment, min_delay, max_delay in messages:
                cur.execute('INSERT INTO bulk_messages (contact_name,phone_number,variable_data,message_text,attachment,min_delay,max_delay,send_status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)', (contact['name'],contact['phone_number'],json.dumps(contact['variable_data']),message,attachment,min_delay,max_delay,'Pending'))
                cur.execute('INSERT INTO message_jobs (message_id,campaign_id,scheduled_at,mode,consent_confirmed) VALUES (%s,%s,%s,%s,%s)', (cur.lastrowid,campaign_id,scheduled_at or datetime.now(),'manual',True))
        return len(messages)

    def save_bulk_message(self, contact_name, phone_number, variable_data, message_text, attachment, min_delay, max_delay):
        # Legacy entry point saves a draft only; no implied consent.
        with cursor() as cur:
            cur.execute('INSERT INTO bulk_messages (contact_name,phone_number,variable_data,message_text,attachment,min_delay,max_delay,send_status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)', (contact_name,phone_number,json.dumps(variable_data),message_text,attachment,min_delay,max_delay,'Draft'))

    def jobs(self):
        return query("SELECT b.*,j.scheduled_at,j.consent_confirmed,j.finished_at FROM bulk_messages b JOIN message_jobs j ON b.id=j.message_id WHERE j.mode=%s ORDER BY CASE WHEN b.send_status='Pending' THEN 0 ELSE 1 END,j.scheduled_at,b.id LIMIT 500", ('manual',))

    def update_status(self, message_id, status):
        if status not in ('Sent','Failed','Cancelled'): raise ValueError('Invalid status.')
        with cursor() as cur:
            cur.execute("UPDATE bulk_messages SET send_status=%s WHERE id=%s AND send_status='Pending'", (status,message_id))
            if cur.rowcount != 1: raise ValueError('Message is no longer pending.')
            cur.execute('UPDATE message_jobs SET finished_at=NOW() WHERE message_id=%s', (message_id,))

    def reschedule(self, message_id, when):
        with cursor() as cur:
            cur.execute("UPDATE message_jobs j JOIN bulk_messages b ON b.id=j.message_id SET j.scheduled_at=%s WHERE j.message_id=%s AND j.mode='manual' AND b.send_status='Pending'", (when,message_id))

    def close_connection(self): pass
