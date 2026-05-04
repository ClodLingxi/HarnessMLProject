# Data Dictionary

| Field | Type | Description |
| --- | --- | --- |
| feature | float | Example input feature. |
| target | integer | Example target label. |

Default in-memory representation is `numpy.ndarray`. Shape is project-defined and must be documented here; it may be 1D, 2D, 3D, sequence-like, image-like, tabular, or another numpy-compatible layout.

The standardized data statistics live in `reports/data_profile.json` with an audit-readable summary in `reports/data_profile.md`. Keep this dictionary aligned with those reports when fields, shapes, targets, or split semantics change.
