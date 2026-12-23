import unittest
from pathlib import Path

from generate_diagram import updated_readme


class TestDiagram(unittest.TestCase):
    def test_readme_matches_graph(self):
        readme = Path(__file__).with_name("README.md").read_text(encoding="utf8")
        self.assertEqual(readme, updated_readme(), "Regenerá Mermaid con generate_diagram.py --mermaid-only")
