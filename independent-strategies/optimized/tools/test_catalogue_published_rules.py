"""Check the generated section, its index rows and the introductory text."""
import os
import unittest
from pathlib import Path

from catalogue_published_rules import (
    HEADING, load_published_rules, published_index_rows, published_rules_section, update_catalogue,
)

REPO = Path(__file__).resolve().parents[3]
SOURCE_REPO = Path(os.environ.get("ATS_PUBLISHED_RULES_SOURCE", REPO))


class PublishedRulesCatalogue(unittest.TestCase):
    def test_catalogue_holds_the_generated_text(self):
        catalogue = (REPO / "independent-strategies/CATALOGUE.md").read_text(encoding="utf-8")
        manifest, record, descriptions = load_published_rules(SOURCE_REPO)
        section = published_rules_section(manifest, record, descriptions)
        self.assertTrue(section.startswith(f"## {HEADING}\n"))
        self.assertEqual(1, catalogue.count("\n" + section + "\n## "))
        self.assertEqual(1, catalogue.count("\n" + "\n".join(published_index_rows(descriptions)) + "\n"))
        self.assertEqual(catalogue, update_catalogue(catalogue, manifest, record, descriptions))


if __name__ == "__main__":
    unittest.main()
