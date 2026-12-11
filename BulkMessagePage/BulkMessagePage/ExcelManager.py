import csv
import re
from pathlib import Path
from openpyxl import load_workbook

class ExcelManager:
    def read_contacts(self, file_path):
        if Path(file_path).suffix.lower() == '.csv':
            with open(file_path, encoding='utf-8-sig', newline='') as f:
                rows = list(csv.reader(f))
        else:
            workbook = load_workbook(file_path, read_only=True, data_only=True)
            try: rows = list(workbook.active.values)
            finally: workbook.close()
        if not rows: raise ValueError('The contact file is empty.')
        headers = [str(v).strip() if v is not None else '' for v in rows[0]]
        if not {'Name','Phone Number'}.issubset(headers):
            raise ValueError("File must contain 'Name' and 'Phone Number' columns.")
        contacts, seen = [], set()
        for line, row in enumerate(rows[1:], 2):
            if not any(v is not None and str(v).strip() for v in row): continue
            data = {h: str(row[i]).strip() if i < len(row) and row[i] is not None else '' for i,h in enumerate(headers) if h}
            name = data['Name']
            phone = re.sub(r'[\s()-]', '', data['Phone Number'])
            if not name or not re.fullmatch(r'\+?[1-9]\d{6,14}',phone):
                raise ValueError(f'Row {line}: enter a name and international phone number (country code, no leading zero).')
            phone = '+' + phone.lstrip('+')
            if phone in seen: continue
            seen.add(phone)
            data['Phone Number'] = phone
            contacts.append({'name':name,'phone_number':phone,'variable_data':data,'consent':data.get('Consent','').casefold() in {'yes','true','1'}})
        if not contacts: raise ValueError('No contacts found.')
        return contacts
