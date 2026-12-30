# Dabali, Handigaun | Same-site availability audit

30 December 2026, Nepal time · OpenAQ 2848864 · Read-only review

**Decision: retain the existing snapshot.** The complete public archive listing returned 736 objects. All filenames match the local daily partitions and every object ETag matches the MD5 of its local compressed bytes. No earlier, later, revised or missing partition was identified. Both PM series already appear in the current hourly CSV with matching timestamps, values and blanks. There are **zero verified new hours** to append or backfill.

## Evidence and boundaries

- [OpenAQ station](https://explore.openaq.org/locations/2848864) · [captured page](remote.html). AirGradient Open Air (O-1PP), instrument record 4975632, CC BY 4.0. The station metadata spans 16 May 2024 03:00 UTC to 19 October 2026 03:00 UTC. The last date applies to the station overall. A listed PM10 sensor does not imply recent PM10 readings.
- [Public archive query](https://openaq-data-archive.s3.amazonaws.com/?list-type=2&prefix=records/csv.gz/locationid=2848864/) · [captured listing](remote.xml). IsTruncated was false. The search covered all returned years, including internal outage periods. All 738 local OpenAQ files, including the original metadata snapshots, passed the project's SHA-256 manifest check.
- The raw records have one location ID, one label (Dabali, Handigaun-2818823) and one coordinate pair (27.68189114 N, 85.28707804 E). Sensor IDs and units are consistent with the station page. These identifiers support continuity within OpenAQ. They cannot independently establish the physical serial number, repairs, calibration history or absence of relocation.
- A public search for the site and provider did not identify an independent historical series with a verified hardware match. The [provider documentation](https://www.airgradient.com/documentation/kb/where-do-i-access-the-api-documentation-api-token-and-local-api/) describes limited public access. No authenticated endpoint was used. The suffix 2818823 alone is insufficient to link another feed. This audit establishes what was available in the returned public responses, not permanent closure of the station or absence of unpublished readings.

## Hourly coverage

All times below are Nepal Time. Inclusive denominators count hourly labels between the stated endpoints. No hours beyond the station's last published reading were included. Concentrations are optical mass estimates in µg/m³.

| Channel | Sensor ID | First local | Last local | Observed | Expected in own span | Missing in own span | Range |
|---|---|---|---|---:|---:|---:|---:|
| PM2.5 | 9235746 | 2024-05-16 08:45 | 2026-10-19 08:45 | 16,502 | 21,265 | 4,763 (22.40%) | 0.31–392.19 |
| PM10 | 9235741 | 2024-05-16 08:45 | 2025-01-14 04:45 | 5,186 | 5,829 | 643 (11.03%) | 0.87–284.79 |

Across the entire 21,265-hour study timeline, PM10 is absent at 16,079 labels (75.61%). Of these, 15,436 follow the last PM10 observation. The cause of discontinuation is unknown. Every PM10 hour has PM2.5. There are 11,316 PM2.5-only hours and 4,763 hours with neither. No additional PM10 appears after the other channels resume.

## Integrity checks

- 87,696 source rows across six parameters. Zero repeated parameter–timestamp keys within the one location. Six values at one timestamp represent different channels. No empty or non-finite numeric values, -999 sentinels or negative PM values were found. Missingness principally takes the form of absent records.
- All raw timestamps use UTC+05:45, with local minute 45 and zero seconds, corresponding to whole UTC hours. The existing processed timeline advances exactly one hour at a time and its UTC and local timestamps agree. [OpenAQ timestamp convention](https://docs.openaq.org/using-the-api/dates-datetimes) uses interval ends. An hourly label does not prove all sub-hourly measurements were present.
- Longest PM2.5 gap was 1,924 hours between reports on 4 March 2025 at 05:45 and 23 May at 10:45. February and April 2025 contain zero PM2.5 measurements. Longest internal PM10 gap was 101 hours between reports on 14 November 2024 at 11:45 and 18 November at 17:45.
- On 24 July 2024 at 17:45 PM10 was below PM2.5. Keep the observation flagged. 5,185 paired hours pass the ordering check. Neither this check nor the absence of duplicate keys validates measurement accuracy.

## Research recommendations

1. Use paired data for within-day comparisons on observed dates. Pre-monsoon is limited to late May and winter stops in January. Avoid annual PM10 claims and estimating missing PM10 from PM2.5.
2. For seasonality use July 2025 through June 2026 separately (8,462 of 8,760 PM2.5 hours, 96.60%). Existing July–October 2026 data can support a partial repeat-season check. Compare the same calendar dates and hours where possible. These are already in the CSV.
3. Check the public listing again before submission. Save new responses separately and compare keys and ETags, including older dates. For each candidate verify site, sensor, hardware provenance, coordinates, units, timezone and interval. Quarantine conflicting values at existing keys for review. Treat changed sensors as separate series until comparability is demonstrated.
4. A target of 50,000 distinct measured PM2.5 hours would require 33,498 additional hours. Even complete coverage of this entire interval would yield only 21,265. Do not count individual channels or weather-only hours as additional PM observations.

## Reproduction

Run `py -3 reports/site_2848864_audit/audit.py` from the project root without optimisation. It checks the captured listing against local files, prints diagnostic counts and a month-by-month coverage table, and checks both PM columns in the existing CSV without writing data. The station page was reviewed separately. The first and last months are partial. The script uses the saved responses and does not refresh them.
