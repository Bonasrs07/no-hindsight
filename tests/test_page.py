"""The numbers written on the page and in the README are the ones the simulator gives."""

import re
from pathlib import Path

from compare import compare

ROOT = Path(__file__).parent.parent


def test_the_published_table_is_true():
    expected = [(end, wins) for _, end, wins in compare()[1:]]
    page = (ROOT / "site/public/index.html").read_text()
    readme = (ROOT / "README.md").read_text()
    assert re.findall(r"<td>(\$[\d,]+)</td><td>(\d+%)</td>", page) == expected
    assert re.findall(r"\| (\$[\d,]+) \| (\d+%) \|", readme) == expected
