from database import query

class DatabaseManager:
    def get_activation_key(self, activation_key):
        rows = query('SELECT * FROM activation_keys WHERE activation_key = %s', (activation_key,))
        return rows[0] if rows else None
