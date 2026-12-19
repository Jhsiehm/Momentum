"""External geographic references in legislative metadata, version 1.

The reference table uses the UN Statistics Division M49 English overview,
https://unstats.un.org/unsd/methodology/m49/overview/ (2026-12-19 snapshot,
SHA-256 b9048114f6e7f2abda83bf03d4263c9d7cd1bd7230e3d0461025ee7839a7a1fb).
Use region and the most specific M49 subgroup (intermediate if present).
The two numeric additions follow the M49 FAQ's statistical codes 158 and
412. Standalone mentions are analytical labels, without a sovereignty claim.
Country labels include separately listed territories. US and its listed
dependencies are omitted. Antarctica is direct-area only. Common short
forms, selected adjectives, historical names, areas and contextual rules are
local choices. No country stance, policy objective or outcome is inferred.
"""
from functools import lru_cache
import re
from unicodedata import normalize

VERSION = "stage-geography-v1"
_GROUPS = {
    ('Africa', 'Northern Africa'): (
        ('DZA', 'Algeria'),
        ('EGY', 'Egypt'),
        ('LBY', 'Libya'),
        ('MAR', 'Morocco'),
        ('SDN', 'Sudan'),
        ('TUN', 'Tunisia'),
        ('ESH', 'Western Sahara'),
    ),
    ('Africa', 'Eastern Africa'): (
        ('IOT', 'British Indian Ocean Territory'),
        ('BDI', 'Burundi'),
        ('COM', 'Comoros'),
        ('DJI', 'Djibouti'),
        ('ERI', 'Eritrea'),
        ('ETH', 'Ethiopia'),
        ('ATF', 'French Southern Territories'),
        ('KEN', 'Kenya'),
        ('MDG', 'Madagascar'),
        ('MWI', 'Malawi'),
        ('MUS', 'Mauritius'),
        ('MYT', 'Mayotte'),
        ('MOZ', 'Mozambique'),
        ('REU', 'Réunion'),
        ('RWA', 'Rwanda'),
        ('SYC', 'Seychelles'),
        ('SOM', 'Somalia'),
        ('SSD', 'South Sudan'),
        ('UGA', 'Uganda'),
        ('TZA', 'Tanzania'),
        ('ZMB', 'Zambia'),
        ('ZWE', 'Zimbabwe'),
    ),
    ('Africa', 'Middle Africa'): (
        ('AGO', 'Angola'),
        ('CMR', 'Cameroon'),
        ('CAF', 'Central African Republic'),
        ('TCD', 'Chad'),
        ('COG', 'Republic of the Congo'),
        ('COD', 'Democratic Republic of the Congo'),
        ('GNQ', 'Equatorial Guinea'),
        ('GAB', 'Gabon'),
        ('STP', 'Sao Tome and Principe'),
    ),
    ('Africa', 'Southern Africa'): (
        ('BWA', 'Botswana'),
        ('SWZ', 'Eswatini'),
        ('LSO', 'Lesotho'),
        ('NAM', 'Namibia'),
        ('ZAF', 'South Africa'),
    ),
    ('Africa', 'Western Africa'): (
        ('BEN', 'Benin'),
        ('BFA', 'Burkina Faso'),
        ('CPV', 'Cabo Verde'),
        ('CIV', 'Côte d’Ivoire'),
        ('GMB', 'Gambia'),
        ('GHA', 'Ghana'),
        ('GIN', 'Guinea'),
        ('GNB', 'Guinea-Bissau'),
        ('LBR', 'Liberia'),
        ('MLI', 'Mali'),
        ('MRT', 'Mauritania'),
        ('NER', 'Niger'),
        ('NGA', 'Nigeria'),
        ('SHN', 'Saint Helena'),
        ('SEN', 'Senegal'),
        ('SLE', 'Sierra Leone'),
        ('TGO', 'Togo'),
    ),
    ('Americas', 'Caribbean'): (
        ('AIA', 'Anguilla'),
        ('ATG', 'Antigua and Barbuda'),
        ('ABW', 'Aruba'),
        ('BHS', 'Bahamas'),
        ('BRB', 'Barbados'),
        ('BES', 'Bonaire, Sint Eustatius and Saba'),
        ('VGB', 'British Virgin Islands'),
        ('CYM', 'Cayman Islands'),
        ('CUB', 'Cuba'),
        ('CUW', 'Curaçao'),
        ('DMA', 'Dominica'),
        ('DOM', 'Dominican Republic'),
        ('GRD', 'Grenada'),
        ('GLP', 'Guadeloupe'),
        ('HTI', 'Haiti'),
        ('JAM', 'Jamaica'),
        ('MTQ', 'Martinique'),
        ('MSR', 'Montserrat'),
        ('BLM', 'Saint Barthélemy'),
        ('KNA', 'Saint Kitts and Nevis'),
        ('LCA', 'Saint Lucia'),
        ('MAF', 'Saint Martin (French part)'),
        ('VCT', 'Saint Vincent and the Grenadines'),
        ('SXM', 'Sint Maarten'),
        ('TTO', 'Trinidad and Tobago'),
        ('TCA', 'Turks and Caicos Islands'),
    ),
    ('Americas', 'Central America'): (
        ('BLZ', 'Belize'),
        ('CRI', 'Costa Rica'),
        ('SLV', 'El Salvador'),
        ('GTM', 'Guatemala'),
        ('HND', 'Honduras'),
        ('MEX', 'Mexico'),
        ('NIC', 'Nicaragua'),
        ('PAN', 'Panama'),
    ),
    ('Americas', 'South America'): (
        ('ARG', 'Argentina'),
        ('BOL', 'Bolivia'),
        ('BVT', 'Bouvet Island'),
        ('BRA', 'Brazil'),
        ('CHL', 'Chile'),
        ('COL', 'Colombia'),
        ('ECU', 'Ecuador'),
        ('FLK', 'Falkland Islands'),
        ('GUF', 'French Guiana'),
        ('GUY', 'Guyana'),
        ('PRY', 'Paraguay'),
        ('PER', 'Peru'),
        ('SGS', 'South Georgia and the South Sandwich Islands'),
        ('SUR', 'Suriname'),
        ('URY', 'Uruguay'),
        ('VEN', 'Venezuela'),
    ),
    ('Americas', 'Northern America'): (
        ('BMU', 'Bermuda'),
        ('CAN', 'Canada'),
        ('GRL', 'Greenland'),
        ('SPM', 'Saint Pierre and Miquelon'),
    ),
    ('Asia', 'Central Asia'): (
        ('KAZ', 'Kazakhstan'),
        ('KGZ', 'Kyrgyzstan'),
        ('TJK', 'Tajikistan'),
        ('TKM', 'Turkmenistan'),
        ('UZB', 'Uzbekistan'),
    ),
    ('Asia', 'Eastern Asia'): (
        ('CHN', 'China'),
        ('HKG', 'Hong Kong'),
        ('MAC', 'Macao'),
        ('PRK', 'North Korea'),
        ('JPN', 'Japan'),
        ('MNG', 'Mongolia'),
        ('KOR', 'South Korea'),
        ('158', 'Taiwan'),
    ),
    ('Asia', 'South-eastern Asia'): (
        ('BRN', 'Brunei'),
        ('KHM', 'Cambodia'),
        ('IDN', 'Indonesia'),
        ('LAO', 'Laos'),
        ('MYS', 'Malaysia'),
        ('MMR', 'Myanmar'),
        ('PHL', 'Philippines'),
        ('SGP', 'Singapore'),
        ('THA', 'Thailand'),
        ('TLS', 'Timor-Leste'),
        ('VNM', 'Vietnam'),
    ),
    ('Asia', 'Southern Asia'): (
        ('AFG', 'Afghanistan'),
        ('BGD', 'Bangladesh'),
        ('BTN', 'Bhutan'),
        ('IND', 'India'),
        ('IRN', 'Iran'),
        ('MDV', 'Maldives'),
        ('NPL', 'Nepal'),
        ('PAK', 'Pakistan'),
        ('LKA', 'Sri Lanka'),
    ),
    ('Asia', 'Western Asia'): (
        ('ARM', 'Armenia'),
        ('AZE', 'Azerbaijan'),
        ('BHR', 'Bahrain'),
        ('CYP', 'Cyprus'),
        ('GEO', 'Georgia'),
        ('IRQ', 'Iraq'),
        ('ISR', 'Israel'),
        ('JOR', 'Jordan'),
        ('KWT', 'Kuwait'),
        ('LBN', 'Lebanon'),
        ('OMN', 'Oman'),
        ('QAT', 'Qatar'),
        ('SAU', 'Saudi Arabia'),
        ('PSE', 'Palestine'),
        ('SYR', 'Syria'),
        ('TUR', 'Türkiye'),
        ('ARE', 'United Arab Emirates'),
        ('YEM', 'Yemen'),
    ),
    ('Europe', 'Eastern Europe'): (
        ('BLR', 'Belarus'),
        ('BGR', 'Bulgaria'),
        ('CZE', 'Czechia'),
        ('HUN', 'Hungary'),
        ('POL', 'Poland'),
        ('MDA', 'Moldova'),
        ('ROU', 'Romania'),
        ('RUS', 'Russia'),
        ('SVK', 'Slovakia'),
        ('UKR', 'Ukraine'),
    ),
    ('Europe', 'Northern Europe'): (
        ('ALA', 'Åland Islands'),
        ('DNK', 'Denmark'),
        ('EST', 'Estonia'),
        ('FRO', 'Faroe Islands'),
        ('FIN', 'Finland'),
        ('GGY', 'Guernsey'),
        ('ISL', 'Iceland'),
        ('IRL', 'Ireland'),
        ('IMN', 'Isle of Man'),
        ('JEY', 'Jersey'),
        ('LVA', 'Latvia'),
        ('LTU', 'Lithuania'),
        ('NOR', 'Norway'),
        ('SJM', 'Svalbard and Jan Mayen Islands'),
        ('SWE', 'Sweden'),
        ('GBR', 'United Kingdom'),
    ),
    ('Europe', 'Southern Europe'): (
        ('ALB', 'Albania'),
        ('AND', 'Andorra'),
        ('BIH', 'Bosnia and Herzegovina'),
        ('HRV', 'Croatia'),
        ('GIB', 'Gibraltar'),
        ('GRC', 'Greece'),
        ('VAT', 'Holy See'),
        ('ITA', 'Italy'),
        ('MLT', 'Malta'),
        ('MNE', 'Montenegro'),
        ('MKD', 'North Macedonia'),
        ('PRT', 'Portugal'),
        ('SMR', 'San Marino'),
        ('SRB', 'Serbia'),
        ('SVN', 'Slovenia'),
        ('ESP', 'Spain'),
        ('412', 'Kosovo'),
    ),
    ('Europe', 'Western Europe'): (
        ('AUT', 'Austria'),
        ('BEL', 'Belgium'),
        ('FRA', 'France'),
        ('DEU', 'Germany'),
        ('LIE', 'Liechtenstein'),
        ('LUX', 'Luxembourg'),
        ('MCO', 'Monaco'),
        ('NLD', 'Netherlands'),
        ('CHE', 'Switzerland'),
    ),
    ('Oceania', 'Australia and New Zealand'): (
        ('AUS', 'Australia'),
        ('CXR', 'Christmas Island'),
        ('CCK', 'Cocos (Keeling) Islands'),
        ('HMD', 'Heard Island and McDonald Islands'),
        ('NZL', 'New Zealand'),
        ('NFK', 'Norfolk Island'),
    ),
    ('Oceania', 'Melanesia'): (
        ('FJI', 'Fiji'),
        ('NCL', 'New Caledonia'),
        ('PNG', 'Papua New Guinea'),
        ('SLB', 'Solomon Islands'),
        ('VUT', 'Vanuatu'),
    ),
    ('Oceania', 'Micronesia'): (
        ('KIR', 'Kiribati'),
        ('MHL', 'Marshall Islands'),
        ('FSM', 'Federated States of Micronesia'),
        ('NRU', 'Nauru'),
        ('PLW', 'Palau'),
    ),
    ('Oceania', 'Polynesia'): (
        ('COK', 'Cook Islands'),
        ('PYF', 'French Polynesia'),
        ('NIU', 'Niue'),
        ('PCN', 'Pitcairn'),
        ('WSM', 'Samoa'),
        ('TKL', 'Tokelau'),
        ('TON', 'Tonga'),
        ('TUV', 'Tuvalu'),
        ('WLF', 'Wallis and Futuna Islands'),
    ),
}
_PLACES = {key: (region, sub, label) for (region, sub), members in _GROUPS.items()
           for key, label in members}

# The longest phrase wins. A name inside an area or a US place does not by
# itself imply a country reference. Avoid generic "Indian", "Korean" and
# "American" adjectives, capital cities, military alliances and two-letter codes.
_ALIASES = {
    "CHN": ("People's Republic of China", "Peoples Republic of China", "Mainland China", "Chinese"),
    "158": ("Republic of China", "Taiwanese", "Taiwan Province of China"),
    "HKG": ("China Hong Kong Special Administrative Region", "Hong Kong SAR"),
    "MAC": ("China Macao Special Administrative Region", "Macao SAR", "Macau"),
    "RUS": ("Russian Federation", "Russian"),
    "UKR": ("Ukrainian",), "BLR": ("Belarusian",), "MDA": ("Republic of Moldova", "Moldovan"),
    "KOR": ("Republic of Korea", "South Korean"),
    "PRK": ("Democratic People's Republic of Korea", "Democratic Peoples Republic of Korea", "North Korean"),
    "JPN": ("Japanese",), "MNG": ("Mongolian",), "VNM": ("Viet Nam", "Vietnamese"),
    "LAO": ("Lao People's Democratic Republic",), "MMR": ("Burma", "Burmese"),
    "BRN": ("Brunei Darussalam",), "PHL": ("Philippine", "Filipino"),
    "TLS": ("East Timor",), "IDN": ("Indonesian",), "THA": ("Thai",),
    "IND": ("Republic of India",), "PAK": ("Pakistani",), "AFG": ("Afghan",),
    "IRN": ("Islamic Republic of Iran", "Iranian"), "IRQ": ("Iraqi",),
    "ISR": ("Israeli", "State of Israel"), "PSE": ("State of Palestine", "Palestinian", "Palestinians"),
    "LBN": ("Lebanese",), "SYR": ("Syrian Arab Republic", "Syrian"), "YEM": ("Yemeni",),
    "JOR": ("Hashemite Kingdom of Jordan", "Kingdom of Jordan", "Jordanian"),
    "TUR": ("Republic of Turkey", "Republic of Türkiye", "Turkish", "Turkey"),
    "ARM": ("Armenian",), "AZE": ("Azerbaijani",), "SAU": ("Saudi",), "ARE": ("Emirati",),
    "QAT": ("Qatari",), "EGY": ("Egyptian",), "LBY": ("Libyan",),
    "SDN": ("Sudanese",), "SSD": ("South Sudanese",), "KEN": ("Kenyan",),
    "ETH": ("Ethiopian",), "SOM": ("Somali",), "NGA": ("Nigerian",),
    "COD": ("Democratic Republic of Congo", "Congo Kinshasa", "Zaire", "DR Congo"),
    "COG": ("Republic of Congo", "Congo Brazzaville"), "TZA": ("United Republic of Tanzania",),
    "LKA": ("Ceylon",), "CPV": ("Cape Verde",), "SWZ": ("Swaziland",), "CIV": ("Ivory Coast",),
    "FRA": ("French Republic",), "DEU": ("Federal Republic of Germany", "German"),
    "GIN": ("Republic of Guinea",), "GEO": ("Republic of Georgia", "country of Georgia",
                                          "Georgia the country", "Georgia country", "Georgian government"),
    "GBR": ("United Kingdom of Great Britain and Northern Ireland", "Great Britain", "Northern Ireland"),
    "CZE": ("Czech Republic",), "BIH": ("Bosnia",), "NLD": ("Netherlands Kingdom of the",),
    "VAT": ("Vatican City", "Vatican"), "NOR": ("Norwegian",), "SWE": ("Swedish",),
    "DNK": ("Danish",), "FIN": ("Finnish",), "CHE": ("Swiss",), "POL": ("Polish government",),
    "ESP": ("Kingdom of Spain",), "GRC": ("Hellenic Republic",),
    "CAN": ("Canadian",), "MEX": ("Mexican", "United Mexican States"),
    "CUB": ("Cuban",), "HTI": ("Haitian",), "NIC": ("Nicaraguan",),
    "VEN": ("Bolivarian Republic of Venezuela", "Venezuelan"), "COL": ("Colombian",),
    "BRA": ("Brazilian",), "ARG": ("Argentine", "Argentinian"), "PER": ("Peruvian",),
    "BOL": ("Plurinational State of Bolivia",), "PAN": ("Panamanian",),
    "AUS": ("Australian",), "FSM": ("Federated States of Micronesia",), "PLW": ("Palauan",),
    "MHL": ("Republic of the Marshall Islands",), "NRU": ("Naoero",), "PNG": ("Papua New Guinean",),
}
_ABBREVIATIONS = {"PRC": "CHN", "DPRK": "PRK", "ROK": "KOR", "DRC": "COD",
                  "UAE": "ARE", "UK": "GBR"}

_AREAS = {
    "Indo-Pacific": ("Indo Pacific region",), "Asia-Pacific": ("Asia Pacific region",),
    "Middle East": ("Middle Eastern",), "Near East": (), "South China Sea": (),
    "East China Sea": (), "Sea of Japan": (), "Taiwan Strait": ("Taiwan Straits",),
    "Strait of Hormuz": ("Straits of Hormuz",), "Strait of Malacca": (),
    "Persian Gulf": ("Arabian Gulf",), "Gulf of Mexico": (), "Gulf of Guinea": (),
    "Gulf of Aden": (), "Gulf of Oman": (), "Red Sea": (), "Black Sea": (), "Caspian Sea": (),
    "Mediterranean": ("Mediterranean Sea",), "Baltic Sea": (), "Baltic states": ("Baltics",),
    "Caribbean": ("Caribbean Sea", "Caribbean Basin"), "Jordan River": (), "Jordan Valley": (),
    "Indian Ocean": (), "Arctic": ("Arctic Ocean",), "Antarctica": ("Antarctic",),
    "Pacific Ocean": (), "Western Pacific": (), "Pacific Islands": ("Pacific Island nations",),
    "Atlantic Ocean": (), "North Atlantic": (), "South Atlantic": (), "North Pacific": (),
    "South Pacific": (), "Pacific Rim": (), "North America": ("Northern America",),
    "Latin America": (), "Latin America and the Caribbean": (), "Central America": (),
    "South America": (), "Western Hemisphere": (), "Northern Triangle": (),
    "Central Asia": (), "East Asia": ("Eastern Asia",), "West Asia": ("Western Asia",),
    "Southeast Asia": ("South Eastern Asia", "South East Asia"), "South Asia": ("Southern Asia",),
    "Korean Peninsula": (), "Korea (unspecified)": ("Korea",), "Caucasus": ("South Caucasus",),
    "Central Europe": (), "Eastern Europe": ("East Europe",), "Western Europe": (),
    "Northern Europe": (), "Southern Europe": (), "Balkans": ("Western Balkans",),
    "European Union": (), "Eurasia": (), "Sub-Saharan Africa": (), "North Africa": ("Northern Africa",),
    "West Africa": ("Western Africa",), "East Africa": ("Eastern Africa",),
    "Central Africa": ("Middle Africa",), "Southern Africa": (), "Horn of Africa": (),
    "Sahel": (), "Lake Chad": (), "Congo Basin": (), "New Guinea": (), "Congo River": (),
    "Gaza": ("Gaza Strip",), "West Bank": (), "Golan Heights": (), "Crimea": (),
    "Xinjiang": ("Xinjiang Uyghur Autonomous Region",), "Tibet": (), "Soviet Union": ("USSR",),
    "Africa": (), "Americas": (), "Asia": (), "Europe": (), "Oceania": (),
    "Micronesia": (), "Polynesia": (), "Melanesia": (),
}
_IGNORE = (
    "New Mexico", "New Mexican", "New Jersey", "American Samoa", "New Britain", "China Lake", "China Grove",
    "China Spring", "New Palestine", "East Palestine", "New Lebanon", "West Lebanon",
    "Guinea pig", "Guinea pigs", "Guinea worm", "Guinea worms", "wild turkey", "wild turkeys",
    "Turkey Creek", "Turkey Run", "Turkey Point", "Turkey River", "Turkey Hill", "Turkey Canyon",
    "Atlantic City", "Panama City Florida", "Panama City FL", "Panama City Beach",
    "Jordan School District", "South Jordan", "West Jordan",
    "Northern Mariana Islands",
)

# Group phrases by initial word. Work per input token stays independent of
# the hundreds of unrelated names. Use identical tokenization for aliases.
_DOTTED = re.compile(r"(?<![A-Za-z0-9])(?:[A-Z]\.){1,3}[A-Z]\.?(?![A-Za-z0-9])")
_TOKEN = re.compile(r"[a-zA-Z0-9]+")
_TRANSLATE = str.maketrans({"’": "'", "‘": "'", "ʼ": "'"})


def _tokens(text):
    if not text.isascii():
        text = normalize("NFKD", text.translate(_TRANSLATE))
        text = "".join(c for c in text if not ("\u0300" <= c <= "\u036f"))
    if "." in text:
        text = _DOTTED.sub(lambda m: m[0].replace(".", ""), text)
    return _TOKEN.findall(text)


def _dictionary():
    phrases = {}
    for key, (_, _, name) in _PLACES.items():
        for phrase in (name, *_ALIASES.get(key, ())):
            phrases[phrase] = ("country", key)
    for name, aliases in _AREAS.items():
        for phrase in (name, *aliases):
            phrases[phrase] = ("area", name)
    for phrase in _IGNORE:
        phrases[phrase] = ("ignore", "")
    by_first = {}
    for phrase, value in phrases.items():
        words = tuple(_tokens(phrase.lower()))
        by_first.setdefault(words[0], {})[words] = value
    return {w: sorted(items.items(), key=lambda x: -len(x[0])) for w, items in by_first.items()}


_INDEX = _dictionary()
_STATES = frozenset(
    "alabama alaska arizona arkansas california colorado connecticut delaware florida hawaii "
    "idaho illinois indiana iowa kansas kentucky louisiana maine maryland massachusetts michigan minnesota "
    "mississippi missouri montana nebraska nevada ohio oklahoma oregon pennsylvania tennessee texas utah "
    "vermont virginia washington wisconsin wyoming".split())
_STATE_CODES = frozenset("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV "
                         "NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())
_FOREIGN = frozenset("embassy diplomatic bilateral sanctions alliance treaty nato trade foreign relations "
                     "minister ambassador imports exports humanitarian visa refugees".split())
_MULTI_STATES = frozenset(("new hampshire", "new jersey", "new mexico", "new york", "north carolina",
                           "north dakota", "south carolina", "south dakota", "rhode island", "west virginia"))
_AMBIGUOUS = {
    "georgia": {"tbilisi", "caucasus", "abkhazia", "ossetia", "nato", "russia", "russian", "moldova",
                "ukraine", "armenia", "azerbaijan", "eurasia", "european"},
    "jordan": {"amman", "hashemite", "israel", "syria", "iraq", "egypt", "lebanon", "palestinian"},
    "turkey": {"ankara", "istanbul", "nato", "syria", "greece", "armenia", "cyprus", "erdogan"},
    "chad": {"africa", "niger", "sahel", "cameroon", "sudan", "libya", "mali"},
    "jersey": {"channel", "guernsey"},
    "reunion": {"island", "madagascar", "mauritius"},
}
_AMERICAN = frozenset(("american", "americans", "heritage", "ancestry"))
_ADJECTIVES = {word.lower() for group in _ALIASES.values() for word in group if " " not in word}


def _credible(key, phrase, words, original, i, j):
    first = phrase[0]
    ahead = words[j] if j < len(words) else ""
    before = words[i-1] if i else ""
    if (first in _ADJECTIVES or phrase[-1] == "korean") and ahead in _AMERICAN:
        return False
    if before in ("state", "county", "city", "town") or words[max(0, i-3):i] in (
            ["the", "state", "of"], ["the", "city", "of"], ["the", "town", "of"]):
        if key not in {"ISR", "PSE"}:
            return False
    if ahead in ("county", "township", "parish", "borough", "avenue", "street", "boulevard", "road"):
        return False
    if first in _AMBIGUOUS and words[max(0, i-2):i] in (["state", "of"], ["city", "of"], ["town", "of"]):
        return False
    if ahead in _STATES or (j < len(original) and original[j] in _STATE_CODES):
        return False
    if " ".join(words[j:j+2]) in _MULTI_STATES:
        return False
    if first == "turkey" and ahead in {"hunting", "farm", "farms", "meat", "production", "poultry", "season"}:
        return False
    if first in _AMBIGUOUS and len(phrase) == 1:
        context = set(words[max(0, i-7):i] + words[j:j+7])
        if context & {"postmaster", "postal", "post", "representative", "senator", "congressman",
                      "congresswoman", "collegiate", "varsity", "poultry", "thanksgiving"}:
            return False
        if before in {"barbara", "jim", "michael", "james", "mike", "mr", "ms", "dr", "honorable"}:
            return False
        if first in {"georgia", "jersey", "reunion"}:
            return bool(context & _AMBIGUOUS[first]) or words[max(0,i-2):i] == ["republic", "of"]
        return bool(context & (_AMBIGUOUS[first] | _FOREIGN) or words[max(0,i-2):i] in (
            ["aid", "to"], ["assistance", "to"], ["government", "of"], ["partnership", "with"]))
    return True


@lru_cache(maxsize=64)
def _scan(text):
    original = _tokens(text)
    words = [token.lower() for token in original]
    countries, direct = set(), set()
    i = 0
    while i < len(words):
        key = _ABBREVIATIONS.get(original[i])
        if key:
            if key != "CHN" or "postal" not in words[max(0, i-8):i+9]:
                countries.add(_PLACES[key])
            i += 1
            continue
        if original[i] == "EU":
            direct.add("European Union")
            i += 1
            continue
        for phrase, (kind, code) in _INDEX.get(words[i], ()):
            j = i + len(phrase)
            if len(phrase) > 1 and tuple(words[i:j]) != phrase:
                continue
            if kind == "area":
                direct.add(code)
            elif kind == "country" and _credible(code, phrase, words, original, i, j):
                countries.add(_PLACES[code])
            i = j
            break
        else:
            i += 1
    return tuple(sorted(countries)), tuple(sorted(direct))


def geography(text):
    """Sorted distinct (region, most specific subgroup, country or area) tuples."""
    return list(_scan(text or "")[0])


def areas(text):
    """Sorted direct area mentions only. No inference from constituent countries."""
    return list(_scan(text or "")[1])
