# Penguin ETL Pipeline

A containerized ETL pipeline that reads penguin measurements from a CSV file,
cleans and summarizes them, and saves the result to a CSV file.

## Purpose

The pipeline does three things:

1. **Extract:** reads the penguins CSV and checks that the required columns exist.
2. **Transform:** removes exact duplicate rows, rejects records with a missing or
   non-positive body mass, converts body mass from grams to kilograms, and
   calculates the penguin count and average body mass by species and island.
3. **Load:** writes the summary to `output/penguin_summary.csv`.

## Data source and credits

- Data format and source: Palmer Penguins dataset. Horst AM, Hill AP, Gorman KB
  (2020). palmerpenguins R package. https://allisonhorst.github.io/palmerpenguins/
  (CC0). Data originally collected by Dr. Kristen Gorman and the Palmer Station
  LTER.
- `data/penguins_sample.csv` is a **small, hand-built sample** in the same format
  as the Palmer Penguins data. It is not the full dataset. It deliberately
  includes one duplicate row, one row with a missing body mass, and one row with
  a negative body mass, so the tests have bad records to reject.
- Code by Daniel Duong.

## Architecture

![Architecture diagram](assets/architecture.png)

All three stages run in one Docker container. The `data/` and `output/` folders
are mounted from the host, so the result persists after the container exits.
There are no external services.

## Requirements

- Docker (tested with Docker Engine on WSL 2 / Ubuntu).
- No Python or other dependencies are needed on the host.
- No environment variables or configuration are required.

## Build

```bash
docker build -t penguin-etl .
```

## Run (sample data)

Run from the repository root:

```bash
docker run --rm -v "$(pwd)/data:/app/data" -v "$(pwd)/output:/app/output" penguin-etl
```

(PowerShell: replace `$(pwd)` with `${PWD}`.)

## Test

```bash
docker run --rm penguin-etl python -m pytest -v
```

This runs 7 tests and exits with a non-zero status if any test fails.

## Output

The result is saved on the host at `output/penguin_summary.csv`. The expected
result for the sample is in `expected_output/penguin_summary.csv`:

| species | island | penguin_count | avg_body_mass_kg |
|---|---|---|---|
| Adelie | Dream | 2 | 3.79 |
| Adelie | Torgersen | 3 | 3.6 |
| Chinstrap | Dream | 1 | 3.5 |
| Gentoo | Biscoe | 2 | 5.1 |

## Run metrics

Every run logs the records read, duplicates removed, records rejected, rows
written, and elapsed time. For the sample data:

```
INFO: Run complete: {'rows_read': 11, 'duplicates_removed': 1, 'rows_rejected': 2, 'rows_written': 4, 'elapsed_seconds': 0.02, 'output_path': 'output/penguin_summary.csv'}
```
## Extra credit

### Published image on GitHub Container Registry (version tag `v1.0`)

The image is public at `ghcr.io/danielduong8/penguin-etl:v1.0`. It runs without
a build or login, and the sample data is included in the image:

```bash
docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/danielduong8/penguin-etl:v1.0
```

The result is saved on the host at `output/penguin_summary.csv`. To run the tests
from the published image:

```bash
docker run --rm ghcr.io/danielduong8/penguin-etl:v1.0 python -m pytest -q
```

### Cloud execution on AWS EC2

I ran the published image on an EC2 instance (Amazon Linux 2023, `t3.micro`,
us-east-1, instance `i-07e4068783c321de8`) on 2026-12-01 using only the command
above, then terminated the instance. The run read 11 rows, rejected 2, removed 1
duplicate, wrote 4 summary rows, saved `output/penguin_summary.csv`, and all 7
tests passed.

![EC2 run: pipeline output, saved file and passing tests](evidence/ec2-run.png)

![EC2 instance running](evidence/ec2-instance.png)

### Run metrics

Every run logs records read, duplicates removed, records rejected, rows written
and elapsed time (see the "Run metrics" section above). The EC2 run logged:

```
INFO: Run complete: {'rows_read': 11, 'duplicates_removed': 1, 'rows_rejected': 2, 'rows_written': 4, 'elapsed_seconds': 0.014, 'output_path': 'output/penguin_summary.csv'}
```

## Project layout

```
etl_pipeline/pipeline.py        extract, transform, load, run_pipeline
tests/test_pipeline.py          7 automated tests
data/penguins_sample.csv        fixed sample input
expected_output/                expected result for the sample
output/                         pipeline output (mounted from the host)
assets/architecture.png         architecture diagram
Dockerfile, requirements.txt    container build and dependencies
```

## License

MIT. See `LICENSE`.