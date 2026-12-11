from database import cursor, query

class ConnectionManager:
    def save_connection(self, phone_number, connection_method, status):
        with cursor(True) as cur:
            if status == 'Connected':
                cur.execute("UPDATE whatsapp_connections SET status='Disconnected', is_active=0 WHERE is_active=1")
            cur.execute('SELECT id FROM whatsapp_connections WHERE connection_method=%s AND phone_number=%s ORDER BY id DESC LIMIT 1', (connection_method, phone_number))
            row = cur.fetchone()
            if row:
                cur.execute('UPDATE whatsapp_connections SET status=%s,is_active=%s WHERE id=%s', (status, status=='Connected',row['id']))
            else:
                cur.execute('INSERT INTO whatsapp_connections(phone_number,connection_method,status,is_active) VALUES (%s,%s,%s,%s)', (phone_number,connection_method,status,status=='Connected'))

    def update_connection_status(self, connection_id, status):
        with cursor() as cur:
            cur.execute('UPDATE whatsapp_connections SET status=%s,is_active=%s WHERE id=%s', (status,status=='Connected',connection_id))

    def get_all_connections(self):
        return query('SELECT * FROM whatsapp_connections ORDER BY id DESC')

    def disconnect(self):
        with cursor() as cur:
            cur.execute("UPDATE whatsapp_connections SET status='Disconnected',is_active=0 WHERE is_active=1")

    def update_latest_qr_connection(self, status):
        self.save_connection('N/A','QR Code',status)
