"""Offline XML and document-key checks, plus synthetic mention separation."""
import unittest
from xml.etree.ElementTree import ParseError

from scripts.stage_bill_text import member_key
from scripts.stage_text_mentions import body_text, labels


class TextMentionTests(unittest.TestCase):
    def test_identity_preserves_version_suffixes(self):
        self.assertEqual(member_key("BILLS-119s408is.xml"), ("s408-119", "is"))
        self.assertEqual(member_key("BILLS-118hr1eas2.xml"), ("hr1-118", "eas2"))
        for name in ("BILLS-119s0is.xml", "BILLS-119hres711ih.xml", "../BILLS-119s408is.xml",
                     "BILLS-119s44.xml", "BILLS-118hr4ih.txt"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                member_key(name)

    def test_plain_legislative_body_preserves_inline_words(self):
        text, bodies = body_text(b'''<?xml version="1.0"?>
            <!DOCTYPE bill PUBLIC "-//US Congress//DTDs/bill.dtd//EN" "bill.dtd">
            <bill><metadata>Russia</metadata><form><official-title>Ukraine</official-title></form>
            <legis-body><section><header>Trade</header><toc><toc-entry>China</toc-entry></toc>
            <text>Prohibit ex<italic>port</italic>s to <quote>Taiwan</quote>.</text>
            <text>A &amp; B</text></section></legis-body><endorsement>France</endorsement></bill>''')
        self.assertEqual((text, bodies), ("Trade Prohibit exports to Taiwan. A & B", 1))

    def test_multiple_bodies_insertions_and_deletions(self):
        text, n = body_text(b'''<bill><legis-body><section changed="deleted"><text>China</text>
            </section><text>Grants <deleted-phrase>to Spain</deleted-phrase>for Ukraine.</text></legis-body>
            <legis-body><text changed="added">Imports from Taiwan.</text></legis-body></bill>''')
        self.assertEqual((text, n), ("Grants for Ukraine. Imports from Taiwan.", 2))

    def test_amendment_namespace_and_missing_text(self):
        text, n = body_text(b'''<amendment-doc xmlns="urn:legislation">
            <engrossed-amendment-form>China</engrossed-amendment-form>
            <engrossed-amendment-body><text>Canada</text></engrossed-amendment-body>
            <attestation>Mexico</attestation></amendment-doc>''')
        self.assertEqual((text, n), ("Canada", 1))
        self.assertEqual(body_text(b'<bill><metadata>Ukraine</metadata></bill>'), ("", 0))
        self.assertEqual(body_text(b'<bill><legis-body/></bill>'), ("", 1))

    def test_entity_declarations_and_malformed_xml_rejected(self):
        with self.assertRaises(ValueError):
            body_text(b'<!DOCTYPE bill [<!ENTITY private "test">]><bill/>')
        with self.assertRaises(ParseError):
            body_text(b'<bill><legis-body>broken</bill>')

    def test_cross_version_mentions_never_form_a_pair(self):
        base = dict(id="hr1-118", version="rh", session=1, sha256="a" * 64, bodies=1)
        first = labels(dict(base, text="A treaty with Ukraine."))
        other = labels(dict(base, text="Prohibit exports.", session=2, sha256="b" * 64))
        self.assertIn("Ukraine", first["countries"])
        self.assertIn("Trade / Export bans", other["concepts"])
        self.assertNotIn("Trade / Export bans", first["concepts"])
        self.assertNotIn("Ukraine", other["countries"])
        self.assertNotIn("text", first)
        self.assertNotEqual(first["session"], other["session"])
        combined = labels(dict(base, text="Prohibit exports to China. Taiwan and China."))
        self.assertEqual(combined["countries"], ["China", "Taiwan"])
        self.assertIn("Trade / Export bans", combined["concepts"])

    def test_zero_matches_retained(self):
        source = dict(id="s5-117", version="is", session=1, sha256="c" * 64, bodies=1)
        row = labels(dict(source, text="One provision."))
        for k in ("countries", "areas", "concepts"):
            self.assertEqual(row[k], [])
        self.assertGreater(row["characters"], 0)
        self.assertEqual(row["sha256"], source["sha256"])
