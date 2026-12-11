from database import cursor, query

class DBManager:
    def save_antiban_settings(self, settings):

        query = """
        INSERT INTO antiban_settings (
            safety_profile,
            min_delay,
            max_delay,
            random_delay,
            max_messages_per_hour,
            max_messages_per_day,
            auto_pause,
            typing_simulation,
            simulate_reading,
            business_hours_only,
            skip_recent_contacts,
            risk_level
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            settings["safety_profile"],
            settings["min_delay"],
            settings["max_delay"],
            settings["random_delay"],
            settings["max_messages_per_hour"],
            settings["max_messages_per_day"],
            settings["auto_pause"],
            settings["typing_simulation"],
            settings["simulate_reading"],
            settings["business_hours_only"],
            settings["skip_recent_contacts"],
            settings["risk_level"]
        )

        with cursor() as cur:
            cur.execute(query, values)


    def get_latest_antiban_settings(self):
        rows = query("SELECT * FROM antiban_settings ORDER BY id DESC LIMIT 1")
        return rows[0] if rows else None

    def close_connection(self): pass
