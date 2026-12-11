from datetime import datetime, timedelta
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, simpledialog
import customtkinter as ctk
from theme import FlatFrame, ScrollPage
from database import query

class SchedulingGUI(FlatFrame):
    def __init__(self, parent, bulk, connection):
        super().__init__(parent, fg_color='#1A1A1D')
        self.bulk, self.connection = bulk, connection
        self.rows = []
        self.opened_id = None
        self.pack(fill='both', expand=True, padx=24, pady=24)
        ctk.CTkLabel(self,text='Scheduling',font=('Segoe UI',26,'bold'),text_color='#FFFFFF').pack(anchor='w')
        ctk.CTkLabel(self,text='Review scheduled messages and record sending results.',font=('Segoe UI',13),text_color='#8A8A93').pack(anchor='w',pady=(4,20))
        panel=FlatFrame(self,fg_color='#222226',border_width=1,border_color='#303036');panel.pack(fill='both',expand=True)
        self.listbox=tk.Listbox(panel,bg='#2A2A2E',fg='#EDEDED',selectbackground='#25352B',selectforeground='#4ADE80',highlightthickness=0, font=('Segoe UI',11),height=12,exportselection=False)
        self.listbox.pack(fill='both',expand=True,padx=16,pady=16)
        self.listbox.bind('<<ListboxSelect>>',self.preview)
        self.details=ctk.CTkTextbox(panel,height=100,fg_color='#2A2A2E',text_color='#EDEDED',wrap='word');self.details.pack(fill='x',padx=16,pady=(0,10));self.details.configure(state='disabled')
        actions=FlatFrame(panel,fg_color='transparent');actions.pack(fill='x',padx=16,pady=6)
        for label,callback in [('Refresh',self.refresh),('Open in WhatsApp',self.open_message),('Mark Sent',lambda:self.finish('Sent')),('Mark Failed',lambda:self.finish('Failed')),('Cancel',lambda:self.finish('Cancelled')),('Reschedule',self.reschedule)]:
            ctk.CTkButton(actions,text=label,command=callback,width=90,fg_color='#25352B',hover_color='#31503B',text_color='#4ADE80').pack(side='left',padx=3)
        self.status=ctk.CTkLabel(panel,text='Messages require individual review and sending in WhatsApp Web.',text_color='#8A8A93',wraplength=680);self.status.pack(fill='x',padx=16,pady=10)

    def refresh(self):
        try:
            if self.bulk.controller is None: return
            self.rows=self.bulk.db_manager.jobs()
            self.listbox.delete(0,'end')
            for r in self.rows:
                label='Due' if r['send_status']=='Pending' and r['scheduled_at']<=datetime.now() else r['send_status']
                self.listbox.insert('end',f"#{r['id']}  |  {r['scheduled_at']:%Y-%m-%d %H:%M}  |  {r['contact_name']}  |  {label}")
            self.status.configure(text=f"{len(self.rows)} queued / historical messages. Select a row to review.")
        except Exception as error: self.status.configure(text=str(error))

    def selected(self):
        selection=self.listbox.curselection()
        if not selection: raise ValueError('Select a message first.')
        return self.rows[selection[0]]

    def preview(self,event=None):
        try: r=self.selected()
        except ValueError: return
        self.details.configure(state='normal');self.details.delete('1.0','end');self.details.insert('1.0',f"{r['phone_number']}\n{r['message_text']}\nAttachment: {r['attachment'] or 'None'}");self.details.configure(state='disabled')

    def open_message(self):
        try:
            r=self.selected()
            if r['send_status']!='Pending' or not r['consent_confirmed']: raise ValueError('Only pending, consent-confirmed messages can be opened.')
            now=datetime.now()
            if r['scheduled_at']>now: raise ValueError('This message is not due yet.')
            settings=query('SELECT * FROM antiban_settings ORDER BY id DESC LIMIT 1')
            if settings:
                s=settings[0]
                if s['business_hours_only'] and not 9<=now.hour<17: raise ValueError('Outside configured business hours.')
                recent=query("SELECT COUNT(*) AS n FROM message_jobs j JOIN bulk_messages b ON b.id=j.message_id WHERE b.send_status='Sent' AND j.finished_at >= %s",(now-timedelta(hours=1),))[0]['n']
                daily=query("SELECT COUNT(*) AS n FROM message_jobs j JOIN bulk_messages b ON b.id=j.message_id WHERE b.send_status='Sent' AND j.finished_at >= %s",(now.replace(hour=0,minute=0,second=0,microsecond=0),))[0]['n']
                if recent>=s['max_messages_per_hour'] or daily>=s['max_messages_per_day']: raise ValueError('Configured message limit reached.')
                if s['skip_recent_contacts'] and query("SELECT b.id FROM bulk_messages b JOIN message_jobs j ON j.message_id=b.id WHERE b.phone_number=%s AND b.send_status='Sent' AND j.finished_at >= %s LIMIT 1",(r['phone_number'],now-timedelta(days=1))): raise ValueError('Contact already marked sent in the last 24 hours.')
                last=query("SELECT MAX(j.finished_at) AS last_sent FROM message_jobs j JOIN bulk_messages b ON b.id=j.message_id WHERE b.send_status='Sent'")[0]['last_sent']
                if last and (now-last).total_seconds()<max(s['min_delay'],r['min_delay']): raise ValueError('Wait until the configured minimum interval has passed.')
            if self.opened_id is not None and self.opened_id!=r['id']: raise ValueError('Record the result of the previously opened message first.')
            if r['attachment']:
                if not Path(r['attachment']).is_file(): raise ValueError('Attachment file is missing.')
                self.clipboard_clear();self.clipboard_append(r['attachment'])
            self.connection.web_manager.open_message(r['phone_number'],r['message_text'])
            self.opened_id=r['id']
            self.status.configure(text='Check the chat and send manually. '+('Attach the file manually (path copied). ' if r['attachment'] else '')+'Return here to record the result.')
        except Exception as error: self.status.configure(text=str(error))

    def finish(self,status):
        try:
            r=self.selected()
            if r['send_status']!='Pending': raise ValueError('Message is no longer pending.')
            if status=='Sent' and self.opened_id!=r['id']: raise ValueError('Open this message in WhatsApp first.')
            if not messagebox.askyesno('Confirm status', 'Did you manually send this message?' if status=='Sent' else f'Mark this message {status.lower()}?'):return
            self.bulk.db_manager.update_status(r['id'],status)
            if self.opened_id==r['id']: self.opened_id=None
            self.refresh()
        except Exception as error:self.status.configure(text=str(error))

    def reschedule(self):
        try:
            r=self.selected()
            if r['send_status']!='Pending': raise ValueError('Only pending messages can be rescheduled.')
            value=simpledialog.askstring('Reschedule','New local time (YYYY-MM-DD HH:MM)',initialvalue=r['scheduled_at'].strftime('%Y-%m-%d %H:%M'),parent=self)
            if value is None:return
            when=datetime.strptime(value,'%Y-%m-%d %H:%M')
            if when<datetime.now():raise ValueError('Choose a future time.')
            self.bulk.db_manager.reschedule(r['id'],when);self.refresh()
        except Exception as error:self.status.configure(text=str(error))
