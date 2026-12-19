from unittest import TestCase

from scripts.stage_members import crosswalk, overlap, service, terms_of


class MemberCrosswalkTests(TestCase):
    def test_term_boundaries_party_history_and_nonvoting_delegates(self):
        split = [{"start": "1999-05-01", "party": "Independent", "caucus": "Democrat"}]
        source = {"terms": [
            dict(start="1997-01-03", end="1999-01-03"),
            dict(type="rep", state="GU", district=0, party="Independent",
                 party_affiliations=split, start="1999-01-06", end="2001-01-03"),
            dict(start="2026-12-19", end="2027-01-03"),
        ]}
        terms = terms_of(source)
        self.assertEqual(len(terms), 1)
        self.assertEqual(terms[0]["party_affiliations"], split)
        self.assertTrue(terms[0]["delegate_or_commissioner"])
        self.assertTrue(overlap(terms[0], 106))
        self.assertFalse(overlap(terms[0], 107))

    def test_chamber_switch_gap_and_overlap(self):
        terms = [dict(chamber="House", start="1999-01-03", end="2001-01-03"),
                 dict(chamber="Senate", start="2001-01-03", end="2007-01-03"),
                 dict(chamber="Senate", start="2009-01-03", end="2015-01-03")]
        self.assertEqual([x["boundary_days"] for x in service(terms)], [0, 731])
        terms[1]["start"] = "2001-01-02"
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            service(terms)

    def test_no_vote_member_and_multiple_aliases_preserved(self):
        sample = b"congress,chamber,bioguide_id,icpsr\n106,House,A000001,123\n106,House,A000001,9123\n"
        term = dict(chamber="House", start="1999-01-06", end="2001-01-03",
                    party_affiliations=[])
        members = {k: dict(terms=[term], source_icpsr=None, service_changes=[])
                   for k in ("A000001", "A000002")}
        panel, audit = crosswalk(members, sample)
        self.assertEqual([r["icpsr_ids"] for r in panel], [[123, 9123], []])
        self.assertIsNone(members["A000001"]["icpsr"])
        self.assertEqual(audit["missing_voteview_ids"], ["A000002"])
        self.assertEqual(audit["voteview_people"], 1)
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            crosswalk(members, sample + b"107,House,A000002,123\n")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            crosswalk(members, sample + b"106,House,A000001,123\n")
