# Committee agenda comparison by Congress

Positive gain means lower Brier score after the change. A gain of 0.001 is a reduction of 0.001 in mean squared probability error. Accuracy uses 0.50. Each probability table links to every scored bill. The forecast windows overlap, so the rows should not be added to estimate an overall benefit.

The [full metrics](metrics.tsv) include natural-log loss, confusion counts, expected events and top hits. [All contrasts](contrasts.tsv) give both 95% intervals. See the [full summary](summary.json) for calibration bins and top IDs. [Errors](errors.tsv) preserve sample shortfalls. The [decision rules](../../../research/STAGE_AGENDA_20261219.md) were fixed before fitting. No screen changes a live forecast.

## 119th Congress · 90 days

23,818 windows on 7,254 bills. Stage is the earlier stage-proxy model. Core is the priority model with the hierarchy, member coalition, scheduling and floor signals. Both adds margins and election timing to Agenda.

| Target | Events / N | Stage Brier | Core Brier | Agenda Brier | Both Brier | Core → Agenda accuracy | Relative Brier gain | 2% screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| [Introduction → activity](cases/intro_next.tsv) | 727 / 7,233 | 0.083152 | 0.080238 | 0.080269 | 0.085097 | 90.10% → 90.06% | -0.04% | No |
| [Committee → floor or passage](cases/committee_next.tsv) | 169 / 970 | 0.187961 | 0.205216 | 0.211020 | 0.189386 | 67.32% → 66.29% | -2.83% | No |
| [Floor → origin passage](cases/floor.tsv) | 28 / 38 | 0.221656 | 0.223028 | 0.231570 | 0.182868 | 73.68% → 73.68% | -3.83% | No |
| [First → second passage](cases/first.tsv) | 21 / 326 | 0.085023 | 0.077878 | 0.078150 | 0.060925 | 91.10% → 90.49% | -0.35% | No |
| [Both → law](cases/second.tsv) | 31 / 33 | 0.048880 | 0.053615 | 0.038997 | 0.055360 | 93.94% → 93.94% | +27.27% | No |
| [Differences → law](cases/resolve.tsv) | 5 / 5 | 0.000031 | 0.000001 | 0.000009 | 0.000528 | 100.00% → 100.00% | -1492.56% | No |
| [Introduction → origin passage](cases/intro.tsv) | 130 / 7,243 | 0.017679 | 0.017423 | 0.017477 | 0.019857 | 98.26% → 98.25% | -0.31% | No |
| [Committee → origin passage](cases/committee.tsv) | 167 / 970 | 0.185503 | 0.202557 | 0.208403 | 0.201678 | 67.11% → 66.19% | -2.89% | No |
| [Day 30 → origin passage](cases/day30.tsv) | 128 / 7,000 | 0.016375 | 0.017108 | 0.016823 | 0.015642 | 97.83% → 97.93% | +1.66% | No |

### Component contributions

Meeting history, batches and advance notices compare a refit omitting that group with Agenda. The political columns add the specified fields to Agenda. **Bold** meets the exploratory support rule. Group contributions overlap. Empty targets have no comparison.

| Target | Meeting history | Batches | Advance notices | Margins | Elections | Both political groups |
|---|---:|---:|---:|---:|---:|---:|
| Introduction → activity | -0.0000140 | +0.0000837 | -0.0000580 | -0.0036443 | -0.0000719 | -0.0048280 |
| Committee → floor or passage | -0.0012749 | -0.0012655 | -0.0044508 | -0.0015292 | +0.0014141 | +0.0216336 |
| Floor → origin passage | -0.0007673 | -0.0002544 | -0.0065132 | +0.0595433 | -0.0049158 | +0.0487020 |
| First → second passage | -0.0021735 | +0.0022392 | +0.0002169 | -0.0089106 | +0.0023193 | +0.0172259 |
| Both → law | +0.0144535 | -0.0010484 | +0.0015421 | -0.0077971 | +0.0019585 | -0.0163635 |
| Differences → law | -0.0000071 | -0.0000045 | -0.0000010 | -0.0004934 | -0.0000002 | -0.0005198 |
| Introduction → origin passage | -0.0000377 | +0.0000024 | +0.0000013 | -0.0020677 | -0.0003860 | -0.0023795 |
| Committee → origin passage | -0.0012558 | -0.0010718 | -0.0047197 | -0.0176514 | +0.0012724 | +0.0067254 |
| Day 30 → origin passage | +0.0000643 | **+0.0001695** | -0.0000104 | **+0.0012380** | -0.0002164 | **+0.0011813** |

### Agenda against Core

Whole date clusters and whole bill families are resampled separately. The last column removes each date cluster in turn and shows the smallest remaining gain. Small effective counts or many tied observations weaken inference.

| Target | Date groups / effective | Largest | Brier gain | Date interval | Family interval | Worst after dropping one group |
|---|---:|---:|---:|---|---|---:|
| Introduction → activity | 356 / 45.0 | 991 | -0.0000313 | [-0.0004691, +0.0004124] | [-0.0003086, +0.0002521] | -0.0000542 |
| Committee → floor or passage | 21 / 1.2 | 882 | -0.0058041 | [-0.0408461, -0.0014298] | [-0.0105588, -0.0012253] | -0.0204294 |
| Floor → origin passage | 26 / 17.6 | 5 | -0.0085423 | [-0.0205486, +0.0000711] | [-0.0186234, -0.0004904] | -0.0099708 |
| First → second passage | 65 / 2.0 | 232 | -0.0002724 | [-0.0029719, +0.0108924] | [-0.0039575, +0.0032218] | -0.0011379 |
| Both → law | 28 / 25.3 | 2 | +0.0146183 | [-0.0008998, +0.0475321] | [-0.0008781, +0.0454678] | -0.0000644 |
| Differences → law | 5 / 5.0 | 1 | -0.0000080 | [-0.0000236, -0.0000000] | [-0.0000236, -0.0000000] | -0.0000100 |
| Introduction → origin passage | 355 / 44.8 | 995 | -0.0000536 | [-0.0002465, +0.0001075] | [-0.0002499, +0.0001462] | -0.0001034 |
| Committee → origin passage | 21 / 1.2 | 882 | -0.0058463 | [-0.0399346, -0.0005210] | [-0.0107296, -0.0011575] | -0.0200359 |
| Day 30 → origin passage | 343 / 44.9 | 956 | +0.0002847 | [-0.0000159, +0.0005900] | [+0.0000375, +0.0005405] | +0.0001123 |

## 118th Congress · 90 days

39,743 windows on 12,190 bills. Stage is the earlier stage-proxy model. Core is the priority model with the hierarchy, member coalition, scheduling and floor signals. Both adds margins and election timing to Agenda.

| Target | Events / N | Stage Brier | Core Brier | Agenda Brier | Both Brier | Core → Agenda accuracy | Relative Brier gain | 2% screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| [Introduction → activity](cases/intro_next.tsv) | 1,199 / 12,127 | 0.079755 | 0.078676 | 0.078916 | 0.081699 | 90.24% → 90.21% | -0.30% | No |
| [Committee → floor or passage](cases/committee_next.tsv) | 223 / 1,661 | 0.142596 | 0.148801 | 0.149353 | 0.204832 | 77.66% → 77.24% | -0.37% | No |
| [Floor → origin passage](cases/floor.tsv) | 103 / 118 | 0.105166 | 0.099119 | 0.102844 | 0.094692 | 88.14% → 88.14% | -3.76% | No |
| [First → second passage](cases/first.tsv) | 56 / 562 | 0.105504 | 0.102626 | 0.101803 | 0.084520 | 85.59% → 86.65% | +0.80% | No |
| [Both → law](cases/second.tsv) | 69 / 76 | 0.098441 | 0.090363 | 0.102939 | 0.137828 | 90.79% → 88.16% | -13.92% | No |
| [Differences → law](cases/resolve.tsv) | 9 / 11 | 0.180663 | 0.181859 | 0.181874 | 0.182506 | 81.82% → 81.82% | -0.01% | No |
| [Introduction → origin passage](cases/intro.tsv) | 177 / 12,174 | 0.014851 | 0.014860 | 0.014978 | 0.019666 | 98.46% → 98.46% | -0.79% | No |
| [Committee → origin passage](cases/committee.tsv) | 220 / 1,661 | 0.141716 | 0.147097 | 0.148216 | 0.220547 | 77.66% → 77.36% | -0.76% | No |
| [Day 30 → origin passage](cases/day30.tsv) | 121 / 11,353 | 0.011523 | 0.011270 | 0.011426 | 0.010949 | 98.60% → 98.54% | -1.38% | No |

### Component contributions

Meeting history, batches and advance notices compare a refit omitting that group with Agenda. The political columns add the specified fields to Agenda. **Bold** meets the exploratory support rule. Group contributions overlap. Empty targets have no comparison.

| Target | Meeting history | Batches | Advance notices | Margins | Elections | Both political groups |
|---|---:|---:|---:|---:|---:|---:|
| Introduction → activity | +0.0000806 | -0.0001521 | -0.0001681 | -0.0244771 | -0.0010975 | -0.0027832 |
| Committee → floor or passage | -0.0001749 | -0.0010684 | -0.0000023 | -0.1552456 | +0.0088510 | -0.0554784 |
| Floor → origin passage | +0.0002124 | -0.0010339 | -0.0021359 | +0.0091196 | -0.0000944 | +0.0081520 |
| First → second passage | +0.0003783 | +0.0009300 | -0.0001984 | -0.0395383 | +0.0112790 | +0.0172829 |
| Both → law | -0.0134489 | +0.0041844 | -0.0032694 | -0.0267935 | +0.0035981 | -0.0348896 |
| Differences → law | -0.0000526 | -0.0000257 | -0.0000084 | -0.0006676 | -0.0000019 | -0.0006326 |
| Introduction → origin passage | -0.0000174 | -0.0000277 | -0.0000699 | -0.0137136 | **+0.0003823** | -0.0046878 |
| Committee → origin passage | -0.0007458 | -0.0011177 | -0.0000276 | -0.1809539 | +0.0094211 | -0.0723313 |
| Day 30 → origin passage | -0.0000715 | -0.0000798 | -0.0000197 | -0.0014811 | **+0.0007088** | +0.0004763 |

### Agenda against Core

Whole date clusters and whole bill families are resampled separately. The last column removes each date cluster in turn and shows the smallest remaining gain. Small effective counts or many tied observations weaken inference.

| Target | Date groups / effective | Largest | Brier gain | Date interval | Family interval | Worst after dropping one group |
|---|---:|---:|---:|---|---|---:|
| Introduction → activity | 363 / 42.5 | 1,642 | -0.0002399 | [-0.0007059, +0.0002303] | [-0.0004467, -0.0000318] | -0.0002993 |
| Committee → floor or passage | 48 / 1.1 | 1,552 | -0.0005525 | [-0.0232630, +0.0025331] | [-0.0035261, +0.0023901] | -0.0102682 |
| Floor → origin passage | 40 / 5.5 | 46 | -0.0037245 | [-0.0121471, -0.0007218] | [-0.0078259, -0.0007263] | -0.0061038 |
| First → second passage | 101 / 2.0 | 401 | +0.0008232 | [-0.0022579, +0.0123698] | [-0.0024666, +0.0043324] | -0.0000747 |
| Both → law | 47 / 23.3 | 11 | -0.0125756 | [-0.0271665, +0.0007121] | [-0.0268934, -0.0012672] | -0.0136328 |
| Differences → law | 9 / 7.1 | 3 | -0.0000148 | [-0.0002523, +0.0002335] | [-0.0002443, +0.0002321] | -0.0001088 |
| Introduction → origin passage | 365 / 42.6 | 1,647 | -0.0001180 | [-0.0003232, +0.0000643] | [-0.0002689, +0.0000280] | -0.0002175 |
| Committee → origin passage | 48 / 1.1 | 1,552 | -0.0011186 | [-0.0308702, +0.0000629] | [-0.0042179, +0.0019592] | -0.0165061 |
| Day 30 → origin passage | 346 / 41.4 | 1,549 | -0.0001561 | [-0.0004061, +0.0000452] | [-0.0003078, -0.0000044] | -0.0001673 |

## 117th Congress · 90 days

36,612 windows on 11,114 bills. Stage is the earlier stage-proxy model. Core is the priority model with the hierarchy, member coalition, scheduling and floor signals. Both adds margins and election timing to Agenda.

| Target | Events / N | Stage Brier | Core Brier | Agenda Brier | Both Brier | Core → Agenda accuracy | Relative Brier gain | 2% screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| [Introduction → activity](cases/intro_next.tsv) | 1,016 / 11,058 | 0.072901 | 0.071272 | 0.071567 | 0.090888 | 91.26% → 91.08% | -0.41% | No |
| [Committee → floor or passage](cases/committee_next.tsv) | 275 / 1,464 | 0.149490 | 0.158914 | 0.158310 | 0.229362 | 73.98% → 74.45% | +0.38% | No |
| [Floor → origin passage](cases/floor.tsv) | 228 / 234 | 0.024091 | 0.023707 | 0.023647 | 0.023019 | 97.44% → 97.44% | +0.25% | No |
| [First → second passage](cases/first.tsv) | 96 / 686 | 0.133675 | 0.120601 | 0.123284 | 0.117014 | 83.67% → 82.51% | -2.23% | No |
| [Both → law](cases/second.tsv) | 164 / 169 | 0.033521 | 0.038409 | 0.047363 | 0.072444 | 95.86% → 94.67% | -23.31% | No |
| [Differences → law](cases/resolve.tsv) | 22 / 24 | 0.082974 | 0.081817 | 0.082664 | 0.082413 | 91.67% → 91.67% | -1.04% | No |
| [Introduction → origin passage](cases/intro.tsv) | 272 / 11,093 | 0.022974 | 0.022370 | 0.022501 | 0.033809 | 97.54% → 97.54% | -0.59% | No |
| [Committee → origin passage](cases/committee.tsv) | 269 / 1,464 | 0.147102 | 0.155637 | 0.154810 | 0.245183 | 74.45% → 75.07% | +0.53% | No |
| [Day 30 → origin passage](cases/day30.tsv) | 239 / 10,420 | 0.019320 | 0.019635 | 0.019493 | 0.020108 | 97.62% → 97.68% | +0.72% | No |

### Component contributions

Meeting history, batches and advance notices compare a refit omitting that group with Agenda. The political columns add the specified fields to Agenda. **Bold** meets the exploratory support rule. Group contributions overlap. Empty targets have no comparison.

| Target | Meeting history | Batches | Advance notices | Margins | Elections | Both political groups |
|---|---:|---:|---:|---:|---:|---:|
| Introduction → activity | -0.0000268 | +0.0000235 | -0.0002739 | -0.0802023 | -0.0014998 | -0.0193206 |
| Committee → floor or passage | +0.0011635 | -0.0019747 | +0.0001995 | -0.1544819 | -0.0009653 | -0.0710515 |
| Floor → origin passage | +0.0003918 | +0.0000187 | -0.0003953 | +0.0015531 | -0.0008965 | +0.0006285 |
| First → second passage | -0.0001228 | -0.0012205 | -0.0004415 | -0.0446925 | -0.0063821 | +0.0062702 |
| Both → law | -0.0026369 | -0.0066605 | -0.0015707 | -0.0217931 | +0.0043749 | -0.0250806 |
| Differences → law | -0.0000385 | -0.0000651 | -0.0001358 | +0.0000631 | -0.0000023 | +0.0002517 |
| Introduction → origin passage | -0.0000573 | -0.0000007 | -0.0000981 | -0.0289682 | -0.0009296 | -0.0113076 |
| Committee → origin passage | +0.0013120 | -0.0019488 | +0.0002234 | -0.1800444 | -0.0011113 | -0.0903724 |
| Day 30 → origin passage | +0.0000804 | +0.0000380 | **+0.0000405** | -0.0026184 | -0.0002335 | -0.0006147 |

### Agenda against Core

Whole date clusters and whole bill families are resampled separately. The last column removes each date cluster in turn and shows the smallest remaining gain. Small effective counts or many tied observations weaken inference.

| Target | Date groups / effective | Largest | Brier gain | Date interval | Family interval | Worst after dropping one group |
|---|---:|---:|---:|---|---|---:|
| Introduction → activity | 388 / 47.0 | 1,475 | -0.0002946 | [-0.0006127, +0.0000669] | [-0.0005406, -0.0000391] | -0.0003221 |
| Committee → floor or passage | 55 / 1.2 | 1,313 | +0.0006034 | [-0.0267330, +0.0021218] | [-0.0027745, +0.0039616] | -0.0154961 |
| Floor → origin passage | 45 / 3.3 | 126 | +0.0000595 | [-0.0018012, +0.0006403] | [-0.0006391, +0.0008120] | -0.0008791 |
| First → second passage | 128 / 2.8 | 412 | -0.0026835 | [-0.0056226, +0.0053244] | [-0.0063864, +0.0010999] | -0.0033336 |
| Both → law | 78 / 7.1 | 62 | -0.0089540 | [-0.0173409, +0.0048600] | [-0.0176342, -0.0015432] | -0.0097370 |
| Differences → law | 19 / 14.4 | 4 | -0.0008470 | [-0.0037593, +0.0009890] | [-0.0034810, +0.0009030] | -0.0012741 |
| Introduction → origin passage | 391 / 47.2 | 1,477 | -0.0001310 | [-0.0003864, +0.0001163] | [-0.0003255, +0.0000656] | -0.0002735 |
| Committee → origin passage | 55 / 1.2 | 1,313 | +0.0008265 | [-0.0275510, +0.0024034] | [-0.0026361, +0.0042558] | -0.0160150 |
| Day 30 → origin passage | 372 / 44.9 | 1,424 | +0.0001417 | [-0.0000230, +0.0003330] | [-0.0000552, +0.0003338] | +0.0000240 |

## 119th Congress · 14 days

776 windows on 766 bills. Stage is the earlier stage-proxy model. Core is the priority model with the hierarchy, member coalition, scheduling and floor signals. Both adds margins and election timing to Agenda.

| Target | Events / N | Stage Brier | Core Brier | Agenda Brier | Both Brier | Core → Agenda accuracy | Relative Brier gain | 2% screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| [Introduction → activity](cases/short_intro.tsv) | 6 / 764 | 0.011923 | 0.011356 | 0.010850 | 0.017909 | 99.21% → 99.21% | +4.46% | No |
| [Committee → floor or passage](cases/short_committee.tsv) | 0 / 12 | 0.025289 | 0.034390 | 0.032876 | 0.001182 | 91.67% → 91.67% | +4.40% | No |

### Component contributions

Meeting history, batches and advance notices compare a refit omitting that group with Agenda. The political columns add the specified fields to Agenda. **Bold** meets the exploratory support rule. Group contributions overlap. Empty targets have no comparison.

| Target | Meeting history | Batches | Advance notices | Margins | Elections | Both political groups |
|---|---:|---:|---:|---:|---:|---:|
| Introduction → activity | +0.0004074 | -0.0003374 | +0.0004798 | -0.0053530 | +0.0003170 | -0.0070592 |
| Committee → floor or passage | -0.0023066 | +0.0048720 | +0.0003564 | +0.0315618 | -0.0070708 | +0.0316944 |

### Agenda against Core

Whole date clusters and whole bill families are resampled separately. The last column removes each date cluster in turn and shows the smallest remaining gain. Small effective counts or many tied observations weaken inference.

| Target | Date groups / effective | Largest | Brier gain | Date interval | Family interval | Worst after dropping one group |
|---|---:|---:|---:|---|---|---:|
| Introduction → activity | 38 / 21.0 | 92 | +0.0005059 | [+0.0001381, +0.0009571] | [+0.0002044, +0.0008411] | +0.0004241 |
| Committee → floor or passage | 5 / 3.1 | 6 | +0.0015145 | [-0.0002399, +0.0024218] | [+0.0001374, +0.0031520] | +0.0002994 |

## 118th Congress · 14 days

1,860 windows on 1,758 bills. Stage is the earlier stage-proxy model. Core is the priority model with the hierarchy, member coalition, scheduling and floor signals. Both adds margins and election timing to Agenda.

| Target | Events / N | Stage Brier | Core Brier | Agenda Brier | Both Brier | Core → Agenda accuracy | Relative Brier gain | 2% screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| [Introduction → activity](cases/short_intro.tsv) | 78 / 1,639 | 0.037648 | 0.037586 | 0.037351 | 0.037813 | 95.55% → 95.55% | +0.62% | No |
| [Committee → floor or passage](cases/short_committee.tsv) | 9 / 221 | 0.048684 | 0.047213 | 0.049911 | 0.038794 | 95.48% → 94.12% | -5.71% | No |

### Component contributions

Meeting history, batches and advance notices compare a refit omitting that group with Agenda. The political columns add the specified fields to Agenda. **Bold** meets the exploratory support rule. Group contributions overlap. Empty targets have no comparison.

| Target | Meeting history | Batches | Advance notices | Margins | Elections | Both political groups |
|---|---:|---:|---:|---:|---:|---:|
| Introduction → activity | **+0.0004290** | +0.0000719 | -0.0002364 | -0.0065763 | -0.0010760 | -0.0004616 |
| Committee → floor or passage | -0.0034270 | -0.0001236 | -0.0005050 | +0.0103916 | +0.0073152 | +0.0111172 |

### Agenda against Core

Whole date clusters and whole bill families are resampled separately. The last column removes each date cluster in turn and shows the smallest remaining gain. Small effective counts or many tied observations weaken inference.

| Target | Date groups / effective | Largest | Brier gain | Date interval | Family interval | Worst after dropping one group |
|---|---:|---:|---:|---|---|---:|
| Introduction → activity | 65 / 35.7 | 150 | +0.0002345 | [-0.0003096, +0.0007091] | [-0.0002176, +0.0006836] | +0.0001424 |
| Committee → floor or passage | 5 / 1.1 | 207 | -0.0026980 | [-0.0028888, +0.0010639] | [-0.0079527, +0.0016586] | -0.0027923 |

## 117th Congress · 14 days

1,296 windows on 1,245 bills. Stage is the earlier stage-proxy model. Core is the priority model with the hierarchy, member coalition, scheduling and floor signals. Both adds margins and election timing to Agenda.

| Target | Events / N | Stage Brier | Core Brier | Agenda Brier | Both Brier | Core → Agenda accuracy | Relative Brier gain | 2% screen |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| [Introduction → activity](cases/short_intro.tsv) | 30 / 1,169 | 0.027686 | 0.028156 | 0.027278 | 0.041236 | 96.58% → 96.75% | +3.12% | No |
| [Committee → floor or passage](cases/short_committee.tsv) | 14 / 127 | 0.094906 | 0.078526 | 0.089489 | 0.098725 | 88.98% → 88.19% | -13.96% | No |

### Component contributions

Meeting history, batches and advance notices compare a refit omitting that group with Agenda. The political columns add the specified fields to Agenda. **Bold** meets the exploratory support rule. Group contributions overlap. Empty targets have no comparison.

| Target | Meeting history | Batches | Advance notices | Margins | Elections | Both political groups |
|---|---:|---:|---:|---:|---:|---:|
| Introduction → activity | **+0.0004738** | -0.0001683 | **+0.0005204** | -0.0281347 | -0.0019456 | -0.0139579 |
| Committee → floor or passage | -0.0075849 | +0.0006881 | -0.0023315 | -0.0137564 | +0.0102296 | -0.0092360 |

### Agenda against Core

Whole date clusters and whole bill families are resampled separately. The last column removes each date cluster in turn and shows the smallest remaining gain. Small effective counts or many tied observations weaken inference.

| Target | Date groups / effective | Largest | Brier gain | Date interval | Family interval | Worst after dropping one group |
|---|---:|---:|---:|---|---|---:|
| Introduction → activity | 78 / 38.5 | 91 | +0.0008778 | [+0.0002857, +0.0015123] | [+0.0003436, +0.0014281] | +0.0007510 |
| Committee → floor or passage | 16 / 6.6 | 38 | -0.0109627 | [-0.0205690, +0.0002933] | [-0.0199163, -0.0027339] | -0.0129848 |
