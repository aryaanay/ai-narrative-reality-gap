import unittest

from src.study import passages


class FilingTextTests(unittest.TestCase):
    def test_tags_duplicate_and_hidden_text(self):
        raw = b"""
        <ix:hidden><p>Hidden text about artificial intelligence and products.</p></ix:hidden>
        <p>We launched an AI assistant for our enterprise customers.</p>
        <p>We launched an AI assistant for our enterprise customers.</p>
        <p>We may introduce products using artificial intelligence in the future.</p>
        <p>Our chair launched an initiative about inventory and staffing.</p>
        """
        hits = list(passages(raw))
        self.assertEqual([flag for _, flag, _ in hits], [True, False])
        self.assertTrue(all("Hidden" not in text for text, _, _ in hits))
