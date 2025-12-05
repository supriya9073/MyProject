from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Item:
    """
    No docstring provided.
    """
    code: str
    label: str
    val: float
    count: int
    exp: Optional[datetime] = None
    grp: str = 'misc'

    def check(self) -> bool:
        """
        No docstring provided.
        """
        if self.count <= 0:
            return False
        if self.exp and datetime.now() > self.exp:
            return False
        return True

    def mod(self, n: int=1) -> bool:
        """
        No docstring provided.
        """
        if self.count >= n:
            self.count -= n
            return True
        return False

CodeComponent(id='models.product.Item.check', node=<ast.FunctionDef object at 0x77d450e30550>, component_type='method', file_path='/home/supriyo/Desktop/DocAgent/DocAgent-main/data/raw_test_repo/models/product.py', relative_path='models/product.py', depends_on=set(), source_code='def check(self) -> bool:\n        """\n        No docstring provided.\n        """\n        if self.count <= 0:\n            return False\n        if self.exp and datetime.now() > self.exp:\n            return False\n        return True', start_line=17, end_line=25, has_docstring=False, docstring='')

