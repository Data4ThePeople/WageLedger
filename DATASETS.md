# Datasets

## BLS Occupational Employment and Wage Statistics (OEWS), May 2025

- **File:** `all_data_M_2025.xlsx`, 413,527 rows. Page: https://www.bls.gov/oes/tables.htm
- **Used for:** everything in the table.
- **Rows kept:** cross-industry, all ownerships, detailed occupations. That is 830 national rows and 141,015 metro rows in 393 metropolitan areas. The "all occupations" row of each area and the national major-group rows are kept for totals and group names.
- **Covers:** wage and salary workers. It leaves out the self-employed, owners and partners of unincorporated firms, workers in private homes and unpaid family workers.
- **What kind of number:** estimates from a model built on three years of employer surveys. BLS gets exact wage rates for most workers. A small share of records come as counts in 12 wage bands ([BLS Handbook of Methods](https://www.bls.gov/opub/hom/oews/concepts.htm)).

### Flags, and what we do with them

| BLS flag | Meaning | In the table |
|---|---|---|
| `**` | Employment not available (2,924 metro rows) | A dash. Left out of the worker total, and the number of jobs left out is shown. |
| `*` in every wage column | Wages not available (1,510 metro rows) | A dash |
| `*` in the hourly columns, `ANNUAL` = TRUE | BLS publishes only annual pay, because these jobs typically work fewer than 2,080 hours a year (7,824 rows with an annual median) | Hourly median = annual median / 2,080, marked with an asterisk |
| `*` in the annual columns, `HOURLY` = TRUE | BLS publishes only hourly pay (194 rows with an hourly median) | Hourly pay shown, annual columns blank |
| `#` | $115 an hour or $239,200 a year, or more (212 metro rows, 208 of them at the median) | "$239,200+" or "$115.00+". In a sort it counts as the lowest it could be. |

A job that BLS does not list for a metro area is not in the table for that area.

### Known limits

- BLS does not use `#` for every high wage. Many metro medians above $239,200 are printed in full.
- For all 132,109 rows with both medians, the hourly figure is within one cent of the annual figure divided by 2,080.
- In 819 metro rows the median, 75th and 90th percentiles are the same number. BLS prints them that way.
- Small jobs in small places have large sampling error. The files in `data/` keep the BLS relative standard errors (`EMP_PRSE`, `MEAN_PRSE`).

### Summary numbers

- **Workers in these jobs:** the sum of published counts for the jobs shown.
- **Middle job's median pay:** the jobs shown are sorted by annual median and the middle one is taken (the higher of the two when the count is even). Jobs are not weighted by workers, so this is not the median pay of workers.
- **Median yearly pay for all workers:** the BLS figure from the area's "all occupations" row.
