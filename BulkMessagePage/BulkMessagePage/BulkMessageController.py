from pathlib import Path

class BulkMessageController:
    def __init__(self, excel_manager, message_builder, message_randomizer, db_manager):
        self.excel_manager = excel_manager
        self.message_builder = message_builder
        self.message_randomizer = message_randomizer
        self.db_manager = db_manager

    def create_preview(self, contacts, message, randomise=False):
        if not contacts: raise ValueError('No contacts found.')
        if not message.strip(): raise ValueError('Enter a message.')
        if randomise: message = self.message_randomizer.get_random_message(message.split('\n'))
        return self.message_builder.build_message(message, contacts[0])

    def save_campaign(self, contacts, message, randomise, attachment, min_delay, max_delay, scheduled_at=None):
        min_delay,max_delay = int(min_delay),int(max_delay)
        if not contacts or not message.strip(): raise ValueError('Contacts and message required.')
        if not 0 <= min_delay <= max_delay: raise ValueError('Invalid delay range.')
        if attachment and not Path(attachment).is_file(): raise ValueError('Attachment not found.')
        if not all(c.get('consent') for c in contacts): raise ValueError('Every contact must have confirmed consent. Set Consent to Yes only for consenting recipients.')
        # Preserve one message per contact; no automatic browser sending.
        messages = [(c,self.create_preview([c],message,randomise),attachment,min_delay,max_delay) for c in contacts]
        return self.db_manager.save_campaign(messages, scheduled_at)
