# What the largest errors show

The [selection and probabilities](errors.md) cover all 14 populated combinations of direction and checkpoint, representing 12 different 119th Congress bills. The selection came **after** scoring. Within each checkpoint and error direction it takes the hierarchy’s largest squared probability error. It is a diagnostic sample, with no substitutions and no model changes. Four combinations had no errors of that sign. The [case tables](comparisons.md) link every prediction, including all the other errors.

All 20,615 fresh outcomes reconciled against the dated projection. I also inspected the action histories for these 12 IDs in the frozen GovInfo BILLSTATUS XML files, including the latest available action and relevant dates. Dates below use those records. Links in the case log lead to the corresponding Congress.gov action pages. Direct opening of those HTML pages for H.R. 4, S. 2503 and S. 3835 failed in the web reader. The independent official links below provided corroboration for those examples. These checks do not establish source completeness or adjudicate missing actions.

| Bill | Result and supporting action | Interpretation |
|---|---|---|
| S. 1593 | A Small Business and Entrepreneurship hearing on May 14, 2025 followed introduction on May 5. | A hearing qualified even without a passage vote. |
| S. 3835 | The committee ordered the postal naming bill reported August 6, after the May 12, 2026 deadline. The [engrossed version](https://www.govinfo.gov/content/pkg/BILLS-119s3835es/xhtml/BILLS-119s3835es.html) records Senate passage on December 8. | Late movement. |
| S. 2503 | The [Senate Commerce Committee](https://www.commerce.senate.gov/press/dem/release/deal-reached-on-bipartisan-rotor-act/) confirms October 21, 2025 committee action and December 17 Senate passage. The XML records unanimous consent. | Both committee predictions missed. The later House suspension failure was outside those targets. |
| H.R. 5062 | A November 12, 2025 report and Union Calendar placement followed the September 3 committee checkpoint. No qualifying floor or passage event by December 2. | Both committee predictions were false alarms. A calendar placement alone does not meet either target. |
| H.R. 9238 | The June 11, 2026 House suspension motion failed 198–218, roll 221, after floor entry on June 10. | All four arms exceeded 99% for origin passage. A floor vote can fail. |
| H.R. 4 | First passage June 12, 2025. [Senate roll 411](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1191/vote_119_1_00411.htm?congress=119&session=1&vote=00411) passed the amended bill 51–48 on July 17. | The hierarchy assigned only 0.384% to second passage. The later public law was a different milestone. |
| S. 3490 | Senate passage December 16, 2025. The House received it and held it at the desk on December 17. No second passage by March 16, 2026. | Transmission did not imply passage. |
| S. 1318 | Both chambers had acted by April 29, 2026. On June 5, the Senate rejected proceeding to the House message 47–52, roll 164. | Differences remained despite two chamber passages. No qualifying law by July 28. |
| S. 4123 | Introduced March 17, 2026 and passed the Senate with an amendment by unanimous consent on March 19. | The hierarchy assigned 0.686% to origin passage. |
| H.R. 4669 | The September 3, 2025 markup ordered the measure reported, 57–3. No recorded origin passage by October 21. | A strong committee vote did not meet the passage target. |
| S. 4472 | The Senate passed the amended measure by voice vote on August 4, 2026, before the August 28 deadline. | Day-30 prediction missed. |
| H.R. 8193 | The House passed the postal naming bill by voice vote on September 16, 2026, after the July 31 deadline. | Day-30 false alarm with later passage. |

None of these dates establish why leaders scheduled a bill or whether its provisions were enacted in another vehicle. Other possible failures include competing priorities, changes in sponsorship or interpretation, amendment exchanges and missing source activity. These are hypotheses only.

## Replaying the source inspection

Run from the repository root with the retained archives. The [holdout manifest](source119.json) binds the two ZIPs. Every ID and its horizon is in the [error list](errors.md).

```sh
python3 -B - <<'PY'
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile
log = Path("docs/operations/runs/2026-12-19-stage-hierarchy/errors.md").read_text()
for k in sorted(set(re.findall(r"\[((?:hr|s)\d+)-119\]", log))):
    kind = "hr" if k.startswith("hr") else "s"
    with ZipFile(f"data/stage-bulk/BILLSTATUS-119-{kind}.zip") as z:
        bill = ET.fromstring(z.read(f"BILLSTATUS-119{k}.xml")).find("bill")
        for a in bill.findall("actions/item"):
            print(k, a.findtext("actionDate"), a.findtext("actionCode"), a.findtext("text"))
PY
```
