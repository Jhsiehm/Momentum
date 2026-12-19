"""Synthetic wording and provenance checks, independent of the historical outcomes."""
from hashlib import sha256
import unittest

from scripts import stage_taxonomy as tk


class TaxonomyTests(unittest.TestCase):
    def test_mechanism_precedence(self):
        cases = [
            ("To designate the United States Postal Service facility at 9 Pine Street as the Hill Post Office.", "postal"),
            ("A bill to designate the Federal courthouse located in Boston as the Doe Courthouse.", "asset"),
            ("To amend title 38 to require the Secretary to conduct a study of veterans' health.", "study"),
            ("A bill to authorize appropriations for military activities.", "funding"),
            ("Making continuing appropriations for the fiscal year.", "appropriation"),
            ("To amend the Internal Revenue Code of 1986 to allow a tax credit for teachers.", "taxrelief"),
            ("To establish a grant program for rural clinics.", "grant"),
            ("To reauthorize a previously authorized grant program.", "reauth"),
            ("To designate certain lands as wilderness.", "territory"),
            ("To provide for the relief of Jane Doe.", "relief"),
            ("To authorize the Postal Service to conduct a study of mail delivery.", "study"),
            ("To facilitate mutual understanding.", "other"),
            ("", "missing"),
        ]
        for title, code in cases:
            with self.subTest(code=code):
                self.assertEqual(tk.mechanism(tk.normalized(title))[0], code)

    def test_industry_sector_title_and_topic_tiebreak(self):
        row = tk.classify("A bill to improve Medicare benefits.", "Health", ["Medicaid", "Mental health"])
        self.assertEqual((row["industry"], row["sector"]), ("Health care", "Medicare"))
        mixed = tk.classify("An act concerning Medicaid and Medicare.", "Health", [])
        self.assertEqual(mixed["sector"], "Health care — mixed")
        supported = tk.classify("A bill concerning Medicaid and Medicare.", "Health", ["Medicare"])
        self.assertEqual(supported["sector"], "Medicare")
        self.assertEqual(tk.classify("", "Health")["sector"], "Health care — general")

    def test_unique_sorted_multilabel_fields_and_no_alphabetical_choice(self):
        row = tk.classify("", "Health", ["Medicare", "Medicaid", "Medicare"], ["zz01", "aa02", "zz01"])
        self.assertEqual(row["sector"], "Health care — mixed")
        self.assertEqual((row["topics"], row["referrals"]), ("Medicaid | Medicare", "aa02 | zz01"))
        self.assertEqual(set(row) | {"id"}, set(tk.FIELDS))

    def test_unknowns_and_reserved(self):
        row = tk.classify("", None)
        self.assertTrue(all(row[k] == "Unknown" for k in tk.FIELDS[1:-1]))
        reserved = tk.classify("To amend the tax code.", "Taxation", reserved=True)
        self.assertEqual((reserved["bill_type"], reserved["industry"]), ("Unknown", "Unknown"))
        self.assertEqual(tk.classify("To amend Medicare.", "Imaginary area")["industry"], "Unknown")
        self.assertIn("conflicting-titles", tk.classify(None, "Health")["basis"])

    def test_xml_uses_only_official_introduced_titles(self):
        def parse(*primary, identity="hr2-115", digest=None):
            entries = ''.join(f'<item><titleType>Official Title as Introduced</titleType><title>{text}</title></item>'
                              for text in primary)
            xml = ('<billStatus><bill><congress>115</congress><type>HR</type><number>2</number>'
                   '<titles><item><titleType>Display Title</titleType><title>Final law</title></item>'
                   + entries + '</titles></bill></billStatus>').encode()
            return tk.introduced(xml, dict(id=identity, sha256=digest or sha256(xml).hexdigest()))
        self.assertEqual(parse(), "")
        self.assertEqual(parse("To name A.", 'To name "A".'), "to name a")
        self.assertIsNone(parse("To name A.", "To name B."))
        with self.assertRaises(ValueError):
            parse(identity="hr3-115")
        with self.assertRaises(ValueError):
            parse(digest="changed")

    def test_postal_naming_override_and_no_exported_title(self):
        title = "To designate the facility of the Postal Service at 123 Sesame Street as the Special Post Office."
        row = tk.classify(title, None)
        self.assertEqual((row["industry"], row["sector"]), ("Public administration", "Postal services"))
        self.assertNotIn("Sesame", str(row))
        self.assertIn("type=postal", row["basis"])
