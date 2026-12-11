import uuid
from pathlib import Path

class MachineManager:
    def generate_machine_id(self):
        path = Path(__file__).resolve().parents[1] / 'machine_id.txt'
        if path.exists() and path.read_text().strip():
            return path.read_text().strip()
        machine_id = str(uuid.uuid4())
        path.write_text(machine_id)
        return machine_id
