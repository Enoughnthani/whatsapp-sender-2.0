import re
class MessageBuilder:
    def build_message(self, message_template, contact):
        values = contact.get('variable_data', {})
        def replace(match):
            key = match.group(1).strip()
            if key not in values: raise ValueError(f'Unknown template variable: {key}')
            return str(values[key] or '')
        return re.sub(r'\{\{([^{}]+)\}\}', replace, message_template)
