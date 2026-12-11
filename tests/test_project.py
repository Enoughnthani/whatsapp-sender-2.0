import sys
import tempfile
import unittest
from pathlib import Path
from datetime import date, timedelta, datetime
from unittest.mock import Mock, patch
from contextlib import contextmanager
from types import ModuleType

ROOT=Path(__file__).resolve().parents[1]
for path in [ROOT, ROOT/'BulkMessagePage'/'BulkMessagePage', ROOT/'ConnectWhatsAppPage'/'ConnectWhatsAppPage']:
    sys.path.insert(0,str(path))
# Unit tests can run without a live connector; database calls are mocked explicitly.
try:
    import mysql.connector
except ImportError:
    mysql=ModuleType('mysql'); mysql.connector=ModuleType('mysql.connector'); mysql.connector.connect=Mock(side_effect=RuntimeError('Live database unavailable in unit tests'))
    sys.modules['mysql']=mysql; sys.modules['mysql.connector']=mysql.connector

from ExcelManager import ExcelManager
from MessageBuilder import MessageBuilder
from MessageRandomizer import MessageRandomizer
from BulkMessageController import BulkMessageController
from DBmanager import DBManager
from ActivationKeyPage.LicenseManager import LicenseManager
from whatsapp_web_manager import WhatsAppWebManager
from connection_manager import ConnectionManager
from openpyxl import Workbook

CONTACT={'name':'Test','phone_number':'+27000000001','variable_data':{'Name':'Test'},'consent':True}

class ContactTests(unittest.TestCase):
    def read_csv(self, content):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'contacts.csv';p.write_text(content);return ExcelManager().read_contacts(p)
    def test_csv(self):
        rows=self.read_csv('Name,Phone Number,Consent,Company\nTest,+27000000001,Yes,Demo\n');self.assertEqual(rows[0]['variable_data']['Company'],'Demo');self.assertTrue(rows[0]['consent'])
    def test_duplicates(self):
        self.assertEqual(len(self.read_csv('Name,Phone Number,Consent\nA,+27000000001,Yes\nB,27000000001,Yes\n')),1)
    def test_no_consent(self):
        self.assertFalse(self.read_csv('Name,Phone Number\nTest,+27000000001\n')[0]['consent'])
    def test_invalid_phone(self):
        with self.assertRaises(ValueError):self.read_csv('Name,Phone Number\nTest,123\n')
    def test_missing_header(self):
        with self.assertRaises(ValueError):self.read_csv('Name,Mobile\nTest,123\n')
    def test_xlsx_blank_column(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'contacts.xlsx';w=Workbook();w.active.append(['Name',None,'Phone Number','Consent']);w.active.append(['A',None,'+27000000001','Yes']);w.save(p);self.assertEqual(ExcelManager().read_contacts(p)[0]['phone_number'],'+27000000001')

class CampaignTests(unittest.TestCase):
    def setUp(self):
        self.db=Mock();self.db.save_campaign.return_value=1;self.c=BulkMessageController(ExcelManager(),MessageBuilder(),MessageRandomizer(),self.db)
    def test_preview(self):self.assertEqual(self.c.create_preview([CONTACT],'Hello {{Name}}'),'Hello Test')
    def test_unknown_variable(self):
        with self.assertRaises(ValueError):self.c.create_preview([CONTACT],'{{Missing}}')
    def test_save(self):
        when=datetime.now();self.assertEqual(self.c.save_campaign([CONTACT],'Hello {{Name}}',False,None,5,10,when),1);self.assertEqual(self.db.save_campaign.call_args.args[0][0][1],'Hello Test');self.assertEqual(self.db.save_campaign.call_args.args[1],when)
    def test_no_consent(self):
        with self.assertRaises(ValueError):self.c.save_campaign([dict(CONTACT,consent=False)],'Hello',False,None,5,10)
        self.db.save_campaign.assert_not_called()
    def test_bad_delay(self):
        with self.assertRaises(ValueError):self.c.save_campaign([CONTACT],'Hello',False,None,10,5)
    def test_missing_attachment(self):
        with self.assertRaises(ValueError):self.c.save_campaign([CONTACT],'Hello',False,'missing-file.txt',5,10)
    def test_empty(self):
        with self.assertRaises(ValueError):self.c.save_campaign([],'Hello',False,None,5,10)
    def test_db_inserts_job(self):
        cur=Mock(lastrowid=17)
        @contextmanager
        def fake_cursor():yield cur
        with patch('DBmanager.cursor',fake_cursor):
            DBManager().save_campaign([(CONTACT,'Hello',None,5,10)])
        self.assertEqual(cur.execute.call_count,2);self.assertEqual(cur.execute.call_args.args[1][0],17)

class LicenseTests(unittest.TestCase):
    def setUp(self):
        self.license=LicenseManager();self.license.database=Mock();self.license.save_activation_key=Mock();self.license.save_expiry_date_from_database=Mock();self.record={'machine_id':'test','status':'Active','username':'Enough','expires_at':date.today()};self.license.database.get_activation_key.return_value=self.record
    def test_valid_through_expiry_day(self):self.assertTrue(self.license.validate_key('key','test','Enough'))
    def test_expired(self):
        self.record['expires_at']=date.today()-timedelta(days=1);self.assertFalse(self.license.validate_key('key','test','Enough'))
    def test_wrong_machine(self):self.assertFalse(self.license.validate_key('key','other','Enough'))
    def test_wrong_username(self):self.assertFalse(self.license.validate_key('key','test','Other'))
    def test_string_date(self):
        self.record['expires_at']=date.today().isoformat();self.assertTrue(self.license.validate_key('key','test','Enough'))

class ConnectionTests(unittest.TestCase):
    def test_no_page(self):self.assertFalse(WhatsAppWebManager().is_logged_in())
    def test_visible_chat(self):
        m=WhatsAppWebManager();m.page=Mock();m.page.is_closed.return_value=False;m.page.locator.return_value.first.is_visible.return_value=True;self.assertTrue(m.is_logged_in())
    def test_closed_page(self):
        m=WhatsAppWebManager();m.page=Mock();m.page.is_closed.return_value=True;self.assertFalse(m.is_logged_in())
    def test_review_requires_connection(self):
        with self.assertRaises(RuntimeError):WhatsAppWebManager().open_message('+27000000001','Hello')
    def test_review_url(self):
        m=WhatsAppWebManager();m.page=Mock();m.is_logged_in=Mock(return_value=True);m.open_message('+27000000001','Hello & welcome');self.assertIn('phone=27000000001',m.page.goto.call_args.args[0]);self.assertIn('Hello+%26+welcome',m.page.goto.call_args.args[0])
    def test_active_flag(self):
        cur=Mock();cur.fetchone.return_value={'id':3}
        @contextmanager
        def fake_cursor(dictionary=False):yield cur
        with patch('connection_manager.cursor',fake_cursor):ConnectionManager().save_connection('N/A','QR Code','Connected')
        self.assertEqual(cur.execute.call_args.args[1],('Connected',True,3))

if __name__=='__main__':unittest.main()
