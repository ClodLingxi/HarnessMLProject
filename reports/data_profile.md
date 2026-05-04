# Data Profile

- Source project path: `/home/lingxi/PycharmProjects/MLProject/SaisNewEnergy`
- Profiling status: `completed_with_limited_netcdf_introspection`
- Generated at (UTC): `2026-05-04T07:15:15Z`

## Profiling Limits

- Mode: `full_csv_plus_netcdf_metadata`
- CSV coverage: full-row scan for all discovered CSV sources.
- NetCDF coverage: file-level metadata only (HDF5 signature, file count, date span, size consistency) due unavailable netCDF reader libraries in this run.

## Data Sources Inspected

1. `train/mengxi_boundary_anon_filtered.csv`
- Role: train features
- Shape: `35039 x 15`
- Time: `2025-01-01 00:15:00` to `2025-12-31 23:45:00`
- Missing values: none

2. `train/mengxi_node_price_selected.csv`
- Role: train target
- Shape: `34922 x 2`
- Time: `2025-01-01 00:15:00` to `2025-12-31 23:45:00`
- Missing values: none in-cell, but 117 missing timestamps versus boundary timeline

3. `test/test_in_feature_ori.csv`
- Role: predict features
- Shape: `5664 x 8`
- Time: `2026-01-01 00:00:00` to `2026-02-28 23:45:00`
- Missing values: none

4. `output_demo.csv`
- Role: submission format example
- Shape: `5664 x 3`
- Columns: `times, 实时价格, power`

5. `all_nc/*.nc`
- Role: meteorological auxiliary source
- File count: `424`
- Date span from filenames: `20250101` to `20260228`
- Container signature: HDF5/netCDF4 (`0x894844460d0a1a0a`)
- Size uniformity: `31461924 bytes` each

6. `competition_sais.json`
- Role: official task and submission contract metadata

## Shape and Dtype Contracts

- CSV sources are tabular rank-2 arrays (`[N, C]`), numeric values parse as float64, `times` parse as `%Y-%m-%d %H:%M:%S`.
- Predict feature schema equals train predicted-feature schema exactly (same 7 feature names and order).
- NetCDF in-file tensor shapes were not introspected in this run; inferred logical dims from task spec are `time/channel/hour/lat/lon`.

## Missing and Invalid Values

- No empty cells in profiled CSV fields.
- Target-timestamp availability issue:
  - Boundary rows: `35039`
  - Price rows: `34922`
  - Missing target timestamps after join: `117`
  - Largest gap day: `2025-09-29` with `95` missing target points.

## Target Summary

- Target column: `A`
- Available in predict set: `False`
- Distribution:
  - min: `-0.318136`
  - q01: `-0.159068`
  - q05: `-0.159068`
  - median: `0.890781`
  - q95: `3.184543`
  - q99: `4.772043`
  - max: `6.518610`
  - negative-ratio: `0.0956`

## Split Summary

- Train period: 2025-01-01 00:15:00 to 2025-12-31 23:45:00
- Predict period: 2026-01-01 00:00:00 to 2026-02-28 23:45:00
- Predict rows: 5664 (`59` days x `96` intervals/day)
- Recommended local_test split: rolling time-based validation on 2025 data, excluding/instrumenting incomplete target days.

## local_test vs final_output Schema Alignment

- Checked: feature names/order/dtypes, timestamp cadence, ID alignment, target availability, submission schema.
- Key differences and risks:
  - Train boundary has both 实际值 and 预测值 fields; predict has only 预测值.
  - Using 实际值 fields in local_test is leakage relative to final_output.
  - Predict feature upper tails exceed train for 风光总加预测值, 风电预测值, 光伏预测值.
  - Price timestamp gaps can corrupt daily profit metrics unless guarded.

## Submission Contract (External)

- Required artifact: single CSV named `output.csv`
- Required columns and order: `times`, `实时价格`, `power`
- Required row count: `96 x D`
- Current test horizon implies `5664` rows
- In-project standardized write path for baseline: `reports/submissions/output.csv`

## Remaining Data Risks

- NetCDF tensor internals need a follow-up reader-enabled audit before implementing heavy NWP feature extraction.
- Exact handling policy for incomplete target days (drop, fill, or weighted objective) must be fixed in Step 3 and mirrored in local_test/final_output.
