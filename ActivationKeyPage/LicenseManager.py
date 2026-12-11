import os
from datetime import datetime, date
from pathlib import Path
from .DatabaseManager import DatabaseManager

class LicenseManager:

    def __init__(self):
        self.key_file = Path(__file__).resolve().parents[1] / "activation_key.txt"
        self.expiry_file = Path(__file__).resolve().parents[1] / "expiry_date.txt"
        self.database = DatabaseManager()


    def validate_key(self, key, machine_id, username=None):

        record = self.database.get_activation_key(key)

        if record is None:
           return False
        
        if username is not None and record.get("username") and record["username"].casefold() != username.casefold():
           return False

        if record["machine_id"] != machine_id:
           return False


        if record["status"] != "Active":
           return False

        expires_at = record["expires_at"]
        if isinstance(expires_at, datetime):
           expires_at = expires_at.date()
        elif isinstance(expires_at, str):
           expires_at = date.fromisoformat(expires_at)

        
        if expires_at < datetime.now().date():
           return False

        self.save_activation_key(key)
        self.save_expiry_date_from_database(expires_at)

        return True
    

    def save_activation_key(self, key):
        with open(self.key_file, "w") as file:
            file.write(key)


    def has_saved_key(self):
        return os.path.exists(self.key_file)


    def get_saved_key(self):
        with open(self.key_file, "r") as file:
            return file.read()
            

    def has_saved_expiry_date(self):
        return os.path.exists(self.expiry_file)


    def get_expiry_date(self):
        with open(self.expiry_file, "r") as file:
            expiry_text = file.read()

        return datetime.strptime(expiry_text, "%Y-%m-%d")


    def is_expired(self):
        expiry_date = self.get_expiry_date()

        return date.today() > expiry_date.date()


    def get_days_left(self):
        expiry_date = self.get_expiry_date()
        remaining_time = expiry_date.date() - date.today()

        return remaining_time.days
    

    def get_status(self):
       if self.is_expired():
         return "Expired"

       return "Active"


    def save_expiry_date_from_database(self, expires_at):
       with open(self.expiry_file, "w") as file:
         file.write(str(expires_at))
