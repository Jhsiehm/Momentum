# Geographic references in bills

The [extractor](../../../../scripts/stage_geography.py) identifies explicit external place names. A country label means that a name or a selected alias appears. It cannot tell an ally from an adversary or determine who benefits, who faces a restriction, or whether a proposed requirement took effect.

## Reference and scope

The English [UN Statistics Division M49 overview](https://unstats.un.org/unsd/methodology/m49/overview/) retrieved on December 19, 2026 supplied the region, subregion, intermediate region where present, country or area name and ISO alpha-3 identifier. The raw HTML SHA-256 was `b9048114f6e7f2abda83bf03d4263c9d7cd1bd7230e3d0461025ee7839a7a1fb`. The code contains the frozen crosswalk. It requires no live lookup or third-party library.

Of 248 source entries, the table omits the United States, American Samoa, Guam, the Northern Mariana Islands, Puerto Rico, the US Minor Outlying Islands and the US Virgin Islands. Antarctica appears only as an area. Two separate analytical labels for Taiwan and Kosovo use the statistical identifiers 158 and 412 discussed in the [M49 FAQ](https://unstats.un.org/unsd/methodology/m49/). This gives 242 country or area labels within five broad regions. These are geographic groupings without a position on sovereignty. The second level uses the most specific subgroup in the source. For example, Russia and Ukraine are in Eastern Europe, Iran in Southern Asia, and China, Taiwan and both Koreas in Eastern Asia.

## Matching

The scanner folds accents, apostrophes and punctuation into word tokens. A first-word index tests candidate phrases longest first. Each distinct result appears once per field. Explicit direct areas such as the Indo-Pacific, Europe, Middle East and South China Sea are counted separately. A country name embedded inside a matched waterway alone does not trigger a country assignment. Several countries or areas may occur in one field.

The manually selected common names, demonyms, historical aliases and contextual exceptions extend the reference table. The People's Republic of China and uppercase PRC map to China. The Republic of China and Taiwan map to Taiwan. Bare Korea is left geographically unspecified. Bare Congo lacks enough information for a country assignment. Papua New Guinea, Equatorial Guinea, Guinea-Bissau and Guinea remain distinct. Georgia, Jordan, Chad and Turkey have local context filters to reduce US-state, personal-name and animal matches. New Mexico, New Jersey and American Samoa are explicitly suppressed. These rules favor precision and can miss short lists or resolve a nearby name incorrectly. Some historical names map to present-day categories. A name in an organization's title, a citation or a repealed rule can still produce a match.

## Verification

The [synthetic tests](../../../../tests/test_stage_geography.py) check seven groups of examples, including alias overlap, missing data, direct areas, US place names, unique output and Unicode. During synthetic testing, a compound Korean-American heritage reference incorrectly generated a country label. The exclusion was extended before scanning. All seven groups then passed locally and with optimized Python in the frozen offline Docker image. The [sample review](mention-review.md) evaluates separate real title and subject fields. Synthetic tests cannot establish accuracy on legislative records.

- Code SHA-256 `e1d164c923a6751d5d6284de2d94aaf1d15a93e9131092860190db1adc60a2af`
- Tests SHA-256 `2766d30cd80a6c968aa1253f8dc4bb59010b5075e2f9eba5c2047dc87cc3ff3f`

From the repository root run `python3 -B -m unittest tests.test_stage_geography`. The container check was equivalent to the command below.

```sh
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --mount type=bind,source="$PWD/scripts",target=/study/scripts,readonly \
  --mount type=bind,source="$PWD/tests/test_stage_geography.py",target=/study/tests/test_stage_geography.py,readonly \
  sha256:aa4a57ef3b8da39798138f4140e95cd2058cb1e0b02f0f6482c17b1a33dbd515 \
  -O -m unittest discover -s tests -p test_stage_geography.py -v
```
