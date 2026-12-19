"""Independent synthetic cases. No bill, model or outcome file needed."""
import unittest

from scripts import stage_geography as geo


def countries(text):
    return {entry[2] for entry in geo.geography(text)}


class GeographyTests(unittest.TestCase):
    def test_taxonomy(self):
        self.assertEqual(len(geo._PLACES), 242)
        self.assertTrue(set(geo._ALIASES) <= set(geo._PLACES))
        self.assertTrue(set(geo._ABBREVIATIONS.values()) <= set(geo._PLACES))
        self.assertEqual(len(set(geo._PLACES.values())), 242)
        for result in (*geo._PLACES.values(), tuple(geo._AREAS)):
            for value in result:
                self.assertTrue(value and not any(c in value for c in "\n\r\t|<>"))

    def test_people_and_republic_are_distinct(self):
        china = [("Asia", "Eastern Asia", "China")]
        taiwan = [("Asia", "Eastern Asia", "Taiwan")]
        for label in ("People’s Republic of China", "People's Republic of China", "PRC", "P.R.C.", "Chinese imports"):
            self.assertEqual(geo.geography(label), china)
        for label in ("Republic of China", "Taiwan", "Taiwanese", "Republic of China (Taiwan)"):
            self.assertEqual(geo.geography(label), taiwan)
        self.assertEqual(geo.geography("PRC and Taiwan, China and Taiwan."), china+taiwan)
        self.assertFalse(geo.geography("Postal Regulatory Commission (PRC)"))
        self.assertFalse(geo.geography("prc or uk or drc or roc"))

    def test_formal_names_and_historical_aliases(self):
        self.assertEqual(countries("Democratic People's Republic of Korea"), {"North Korea"})
        self.assertEqual(countries("D.P.R.K., ROK and the Republic of Korea"), {"North Korea", "South Korea"})
        self.assertEqual(countries("Burma, Ceylon, Zaire, Swaziland and Cabo Verde"),
                         {"Myanmar", "Sri Lanka", "Democratic Republic of the Congo", "Eswatini", "Cabo Verde"})
        self.assertEqual(geo.geography("Russian Federation and Ukraine"),
                         [("Europe", "Eastern Europe", "Russia"), ("Europe", "Eastern Europe", "Ukraine")])
        self.assertEqual(geo.geography("Islamic Republic of Iran"), [("Asia", "Southern Asia", "Iran")])
        self.assertEqual(countries("United Kingdom of Great Britain and Northern Ireland, Japan and Saudi Arabia"),
                         {"United Kingdom", "Japan", "Saudi Arabia"})

    def test_no_nested_country(self):
        for name in ("Equatorial Guinea", "Papua New Guinea", "Guinea-Bissau", "South Sudan",
                     "Federated States of Micronesia", "Dominican Republic", "North Macedonia"):
            self.assertEqual(countries(name), {name})
        self.assertEqual(countries("Guinea and Papua New Guinea"), {"Guinea", "Papua New Guinea"})
        self.assertEqual(countries("New Guinea, Congo Basin, Guam, American Samoa, Puerto Rico"), set())
        self.assertEqual(countries("Côte d’Ivoire and Ivory Coast"), {"Côte d’Ivoire"})
        self.assertEqual(countries("U.S.-Mexico border and New Mexico"), {"Mexico"})

    def test_disambiguation(self):
        for sample in ("Georgia", "Jordan", "Turkey", "Chad", "Jersey", "Korea",
                       "Georgia and New Mexico", "the State of Georgia and Ukraine",
                       "Representative Jim Jordan on foreign relations", "wild turkey hunting",
                       "turkey production and imports", "Cherokee Indian tribe", "China Lake",
                       "Lebanon, New Hampshire", "Lebanon, PA", "East Palestine, Ohio",
                       "Panama City Beach, Florida", "Chinese American heritage", "guinea pigs"):
            with self.subTest(sample=sample):
                self.assertEqual(countries(sample), {"Ukraine"} if "Ukraine" in sample else set())
        self.assertEqual(countries("Republic of Georgia and NATO partnership with Turkey"), {"Georgia", "Türkiye"})
        self.assertEqual(countries("humanitarian assistance to Jordan and Lebanon"), {"Jordan", "Lebanon"})
        self.assertEqual(countries("occupation of Georgia by Russia"), {"Georgia", "Russia"})

    def test_direct_areas(self):
        sample = "Indo-Pacific, Middle East, Europe, South China Sea and East China Sea"
        self.assertEqual(geo.areas(sample), ["East China Sea", "Europe", "Indo-Pacific", "Middle East", "South China Sea"])
        self.assertFalse(geo.geography(sample))
        self.assertEqual(geo.areas("Iran, Russia, Ukraine and North Korea"), [])
        self.assertEqual(geo.areas("Gulf of Mexico, Taiwan Strait, Africa and Africa"),
                         ["Africa", "Gulf of Mexico", "Taiwan Strait"])
        self.assertFalse(geo.geography("Gulf of Mexico, Jordan River and Taiwan Strait"))

    def test_blank_unicode_and_independent_results(self):
        self.assertEqual(geo.geography(None), [])
        self.assertEqual(geo.areas(""), [])
        self.assertEqual(countries("Türkiye, Turkiye and Turkey"), {"Türkiye"})
        self.assertEqual(countries("Russia’s energy exports\nand\tIran"), {"Russia", "Iran"})
        geo.geography("Iran").clear()
        self.assertEqual(countries("Iran"), {"Iran"})
        self.assertFalse(geo.geography("Polishing standards and North Korean-American history"))


if __name__ == "__main__":
    unittest.main()
