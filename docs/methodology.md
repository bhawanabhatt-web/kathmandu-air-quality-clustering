# Hourly preprocessing

Notebook 02 removes exact copies and stops on conflicting station readings. The hourly grid spans the first through last OpenAQ timestamp. Missing hours remain empty for station variables. Extreme readings are retained.

POWER missing codes (-999) become nulls. Weather products are left-joined by exact UTC hour, with one row per station hour. Local time uses Asia/Kathmandu. Equal timestamps do not establish identical averaging intervals. OpenStreetMap provides static context only.

For paired analyses, select rows where `pair_passes_order_check` is true. This requires both readings and PM10 ≥ PM2.5. Review flagged values independently for single-pollutant analyses. Never filter the full PM2.5 series by pair availability.
