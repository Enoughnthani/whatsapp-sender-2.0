# WhatsApp Sender 2.0 — Original structure, repaired

Run the original `main.py` from VS Code. The original Dashboard, login, theme and four feature directories have been retained. The new SchedulingPage uses the same dark palette. No WhatsApp Business API or WA_* values are required for the browser review workflow.

## Setup (Windows / XAMPP)

1. Extract this ZIP into a new folder. Open the `whatsapp-sender-2.0` folder in VS Code.
2. Start MySQL in XAMPP. The included `.env` is configured for local XAMPP (root, blank password, port 3306). Adjust it if your installation differs.
3. In the VS Code terminal run:

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python setup_database.py
python main.py
```

`schema.sql` can alternatively be imported in phpMyAdmin. It creates missing tables only and does not drop existing tables or repair their incorrect columns. If an existing table has missing columns, back it up and compare `SHOW CREATE TABLE` with the schema before migrating. `message_jobs` is the additional queue table. Your activation data is not overwritten. The existing machine ID file is retained. If your database is empty, import `insert_whatsapp_data.sql` separately to add the original local test activation (Enough / 1234) and a cancelled dummy message. Do not use this predictable key in production.

## Workflow

- Activation validates the username (when stored), machine ID, status and date against MySQL. Saved keys are revalidated on activation.
- Connect WhatsApp: choose QR Code or Phone Number, click Open WhatsApp Web. The application opens its own persistent Chrome profile (`whatsapp_session`); when Chrome is unavailable it uses Playwright Chromium. A personal Chrome tab is not automatically shared with this separate profile. Link the account once, then click Check Login Status. Phone-number linking uses the actual WhatsApp form; complete its prompts in the browser. Save Connection also checks the actual browser. Disconnect closes the browser and updates the DB; it does not unlink WhatsApp devices. Log out in WhatsApp itself to unlink.
- Bulk Messaging: upload XLSX or CSV with Name, Phone Number (international format), Consent, and optional custom columns. Only set Consent=Yes for actual consenting recipients. Preview supports `{{Name}}` and other column names. Start Campaign saves the whole campaign transactionally, with optional scheduled local time (`YYYY-MM-DD HH:MM`).
- Scheduling: select a due message, click Open in WhatsApp, review recipient and content, then send it in the browser yourself. If an attachment is present, attach it yourself (the file path is copied). Return to the app and mark Sent or Failed. You can also cancel or reschedule pending messages. Scheduled messages become due at the selected time; this is not unattended sending or a background service. The list shows up to 500 records with pending rows first. Refresh the list to see updated due times.
- Dashboard: counts are queried from MySQL when the page is opened. Successful means user-confirmed sent, not WhatsApp delivery confirmation. Connection reflects the managed browser session on refresh.
- Anti-ban Settings: manual mode uses the minimum interval, hourly/daily limits, business hours and recent-contact filtering based on manually recorded Sent messages. These are local safeguards, not a guarantee against account restrictions. Random delays, simulated typing/reading and message randomisation are disabled. The maximum delay, safety profile and risk level are stored preferences only. Limits always pause the review workflow.

## Tests and limitations

Run `python -m unittest discover -s tests -v`. Tests cover contact import, validation, preview, campaign creation, licence date checks and browser state logic using mocks. See TEST_RESULTS.txt for the actual run. Live Chrome/WhatsApp login and MySQL on Windows require your environment. The app does not automatically send messages, detect delivery receipts, or share an existing personal Chrome session. The original optional standalone launch scripts are retained; `main.py` is the supported integrated entry point.
