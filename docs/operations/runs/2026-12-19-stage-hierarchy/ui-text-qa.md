# Bill text and application verification · 19 December 2026

The public score files and read-only view agreed. The XML audit verified source identity and coverage. It did not fit a model, evaluate the meaning of every tag, establish a policy target or authorize a forecast change.

## Source and extraction checks

[GovInfo bulk XML](https://www.govinfo.gov/bulkdata/BILLS) supplied 20 H.R. and S. ZIPs from both sessions of Congresses 115–119. Two concurrent downloads at most, with no individual document requests. All response types and lengths, ZIP checksums, member identities and archive digests passed on capture and local replay. The [source manifest](body-sources.json) records dates, URLs and checksums. The ZIPs contained 761,089,787 compressed bytes and 2,865,425,758 XML bytes. Public archives may subsequently change.

The offline body extractor retained text inside legislative and amendment bodies, including quoted and inserted material. It skipped forms, external metadata, marked tables of contents and explicit deletions. It recognized a body element in all 91,262 documents, with no XML parse failures. Of 74,254 status IDs, 73,862 had XML and 73,275 had introduced XML. The [gap register](coverage-gaps.json) identifies 392 without XML and 587 with later versions only. A separate Python pass reopened all 20 ZIPs, recomputed all 91,262 XML SHA-256 values and matched each physical document to the local scan, checking strict row order and sorted, unique label sets. The one repeated bill/version key, `hr1516-118 / rh`, has distinct XML in sessions 1 and 2. Both records were retained.

**Source exception inspected directly.** The sole version of [H.R. 3239, 117th](https://www.congress.gov/bill/117th-congress/house-bill/3239/text), `ih` in session 1, has a title in its form and an empty `<legis-body></legis-body>`. Its raw SHA-256 is `aca10e311f2b8b945bc466c90d4ae034f0cc973e32a9e90882cd9accfa309015`. Thus 73,861 IDs have nonempty body text and 73,274 have nonempty introduced text. Of all physical documents, 30,015 have no tags, including this empty source. Country, named area and action hits occur in 9,676, 4,795 and 60,123 documents respectively. These overlap. The [scan manifest](body-manifest.json) records rule hashes and the local JSONL digest `2148619364ba5d41edafcad31aedadb4afc0a5927fd0e61f493fc665a6e4ca7a`. See the [public version register](body-versions.tsv) and [separate mention review](mention-review.md).

## Programmatic and visual checks

- Normal and optimized Python each passed 7 extraction tests and 8 report HTTP tests. The latter used temporary files and a failing database constructor. Missing and malformed files, unsupported filters, writes, cross-session false pairs, deduplication and bounded pages were exercised. Node syntax and scoped Git whitespace checks passed.
- An independent read of [category scores](category-scores.tsv) matched all 28 fields for 69,228 rows across 216 filtered HTTP responses. This checks transport, not the model computations.
- A disposable loopback fixture copied public files and web assets, stubbed unrelated chat, settings and monitoring calls, and blocked the store. Playwright ran Chromium at 1280 × 780 and 390 × 844 on synthetic fixtures and then actual results. On the [actual summary](summary.json), checks covered 27 cohort/target combinations, all four models, Brier and log loss, 50% accuracy, decision counts, both practical screens, paired interval text, sparse/empty warnings, keyboard focus, search, download equality, pagination, retries and independent loading of the earlier reports. The extra exclusion cohort showed four empty targets and four further targets with only one outcome. The title-defined China/export-ban group in the new-family introduction-to-movement sample showed no cases. A browser reload in an earlier fixture cancelled outstanding original-report requests and logged broken pipes on that temporary server. The final run awaited the original report before closing and completed without browser or server exceptions.
- A separate direct TSV count agreed with the body lookup for China (2,774 bills, 3,500 versions), Ukraine (650, 852), Taiwan (491, 679), China plus export bans (79, 105) and the latter pair plus Gulf of Mexico (12, 20). Introduced-only results for the pair and triple were 59 and 5 bills. These counts span all five Congresses. The algorithm requires one document, even if the words occur in unrelated sections. It cannot show whether a ban targets China. The browser checked displayed session/version codes and Congress.gov link construction without following external links.
- I visually inspected desktop and mobile screenshots for the category and bill text panels. The wide score table scrolls inside its own region. The checks did not access a live workspace, change forecasts or assess other browsers, assistive technologies or individual external pages.

## Reproduction

Run from the repository root. The initial download needs network access. All further source and scan checks are local. The cache was built with three workers, then the scan used four. A 200-document extraction-cache probe assessed matcher execution before the full scan, without outcomes or rule tuning.

```sh
python3 -m scripts.stage_bill_text --download
python3 -m scripts.stage_bill_text
mkdir -p data/hierarchy-20261219/text-scan
stage_text_docker() {
  workers=$1
  shift
  docker run --rm --network none --read-only --cpus "$workers" --cap-drop ALL \
    -v "$PWD/scripts:/study/scripts:ro" -v "$PWD/tests:/study/tests:ro" \
    -v "$PWD/data/stage-study/projection3:/study/data/stage-study/projection3:ro" \
    -v "$PWD/data/hierarchy-20261219/text:/study/data/hierarchy-20261219/text:ro" \
    -v "$PWD/data/hierarchy-20261219/text-scan:/study/data/hierarchy-20261219/text-scan:rw" \
    momentum-stage:v1 "$@"
}
stage_text_docker 3 -m unittest -v tests.test_stage_text_mentions
stage_text_docker 3 -O -m unittest -v tests.test_stage_text_mentions
stage_text_docker 3 -c 'from scripts.stage_text_mentions import prepare_cache, OUT;prepare_cache(OUT,3)'
stage_text_docker 4 -m scripts.stage_text_mentions --workers 4
python3 -m unittest tests.test_stage_backtest_http -v
python3 -O -m unittest tests.test_stage_backtest_http
node --check web/stage-backtest.js
git diff --check -- engine/server.py tests/test_stage_backtest_http.py web/stage-backtest.js web/research-lab.css
```

The one-off local checks ran via Python and Node standard input. Equivalent scripts remain under ignored `data/hierarchy-20261219/ui-text-qa/` with the machine-specific Playwright runtime. They are separate from the committed test suite. The fixture prints its port and temporary root. Supply those values to the checks in another shell, then stop the fixture.

```sh
qa=data/hierarchy-20261219/ui-text-qa
python3 "$qa/compare_xml.py"
python3 "$qa/body_counts.py"
PYTHONPATH=. python3 -u "$qa/fixture.py"
# In another shell with qa, port and tmp set
python3 "$qa/compare_scores.py" "$port"
node "$qa/check.cjs" "$port" "$tmp"
# Use SYNTHETIC=1 on a separate fixture launch and synthetic.cjs for synthetic scores.
```

| Public input | SHA-256 |
| --- | --- |
| summary.json | `f84697782da739ecb494f730060c5dc8fe9fd82ec1a47c42553d0752e53f3e81` |
| category-scores.tsv | `68c9941bf817ddcc949b1e30babac9ab476af20adc023cf5fc53e3a50bcfd354` |
| body-versions.tsv | `786ea0ca1ccfc7791c29d07b43e9ab087df1ec23e1790ce72b1bb0ea102f1590` |
