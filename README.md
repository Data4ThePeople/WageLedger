# The Wage Ledger

A searchable table of what 830 occupations pay in the United States and in 393 metro areas: employment, hourly and annual median pay, and the range from the 10th to the 90th percentile.

## Links

- Table: https://data4thepeople.github.io/WageLedger/
- How it was built: https://www.data4thepeople.com/p/the-wage-ledger/
- Post: https://www.data4thepeople.com/p/turning-over-rocks/

## What's here

- `dist/index.html`: the table, one self-contained page with all 394 areas inside. GitHub Pages serves this folder.
- `src/`: the page's template and style sheet.
- `data/national.csv.gz`, `data/metro.csv.gz`: the rows we use, as BLS published them, flags included.
- `scripts/extract.py`: cuts those rows out of the BLS workbook.
- `scripts/build.py`: builds the page. It stops if a number published in the posts does not match the BLS file.
- `scripts/pictures.py`: draws the covers for the two posts.
- `DATASETS.md`: what the data is and its known limits.

## Data source

U.S. Bureau of Labor Statistics (BLS), Occupational Employment and Wage Statistics (OEWS), May 2025, "All data" file: https://www.bls.gov/oes/tables.htm

## How to rebuild

Download and unzip the "All data" file, then:

```sh
python3 scripts/extract.py path/to/all_data_M_2025.xlsx
python3 scripts/build.py
```

Both scripts use only the Python standard library. The first step is not needed unless the data changes. `scripts/pictures.py` also needs matplotlib, Pillow and the Data 4 The People chart theme, which is not in this repo.

## Method notes

- Employment, wages and percentiles are the BLS figures, unchanged.
- An asterisk marks an hourly median that is our figure: annual median divided by 2,080 hours. BLS publishes only annual pay for these jobs, such as teachers and pilots, which typically work fewer than 2,080 hours a year.
- A dash means BLS did not publish a figure. It is never zero, and it is left out of every total.
- "$239,200+" means BLS gives only "$239,200 a year or more."
- To open the table on a place or a search, add it to the address: `?area=45780&q=surgeons&sort=emp:-1`.
