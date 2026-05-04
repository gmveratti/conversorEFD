from dataclasses import dataclass
from typing import List, Optional

@dataclass
class SpedRecord:
    reg: str
    fields: List[str]
    line_number: int
    parent: Optional['SpedRecord'] = None

    def get_field(self, index: int) -> str:
        # SPED fields are 1-indexed in many documentations (index 1 is REG)
        # But in list they are 0-indexed. fields[0] is usually empty because of the first pipe.
        # Based on my previous read: |0000|006|... -> fields[1] is '0000'
        try:
            return self.fields[index]
        except IndexError:
            return ""

    def __repr__(self):
        return f"Record({self.reg}, Line: {self.line_number})"
