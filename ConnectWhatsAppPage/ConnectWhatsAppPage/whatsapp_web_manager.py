from pathlib import Path
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright, Error

class WhatsAppWebManager:
    def __init__(self):
        self.playwright = self.browser = self.page = None
        self.profile = Path(__file__).resolve().parents[2] / 'whatsapp_session'

    def open_whatsapp_web(self):
        if self.page is not None and not self.page.is_closed():
            self.page.bring_to_front()
            return
        self.close_browser()
        self.playwright = sync_playwright().start()
        try:
            self.browser = self.playwright.chromium.launch_persistent_context(str(self.profile), headless=False, channel='chrome')
        except Error:
            try:
                self.browser = self.playwright.chromium.launch_persistent_context(str(self.profile), headless=False)
            except Exception:
                self.close_browser()
                raise
        self.page = self.browser.pages[0] if self.browser.pages else self.browser.new_page()
        self.page.set_default_timeout(5000)
        if not self.page.url.startswith('https://web.whatsapp.com'):
            self.page.goto('https://web.whatsapp.com', wait_until='domcontentloaded', timeout=15000)
        self.page.bring_to_front()

    def close_browser(self):
        try:
            if self.browser: self.browser.close()
        except Error:
            pass
        finally:
            self.browser = self.page = None
            if self.playwright:
                try: self.playwright.stop()
                finally: self.playwright = None

    def is_logged_in(self):
        if self.page is None or self.page.is_closed(): return False
        try:
            return self.page.locator('#pane-side, #chat-list, [data-testid="chat-list"]').first.is_visible()
        except Error:
            return False

    def open_phone_number_linking(self, phone_number):
        # WhatsApp controls the linking form and country selection. Do not guess fields.
        self.open_whatsapp_web()
        if self.is_logged_in(): return True
        try:
            self.page.get_by_text('Log in with phone number', exact=True).first.click(timeout=5000)
            return True
        except Error:
            return False

    def open_message(self, phone_number, message):
        if not self.is_logged_in(): raise RuntimeError('Open WhatsApp Web and check login status first.')
        url = 'https://web.whatsapp.com/send?' + urlencode({'phone':phone_number.lstrip('+'), 'text':message})
        self.page.goto(url, wait_until='domcontentloaded', timeout=15000)
        self.page.bring_to_front()
