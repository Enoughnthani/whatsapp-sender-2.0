from database import connect
class DBManager:
    def get_connection(self):
        return connect()
