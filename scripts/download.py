from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

BASE = "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets"
DATASETS = ["eco2mix-national-cons-def", "eco2mix-national-tr"]

Path("data/raw").mkdir(parents=True, exist_ok=True)

for name in DATASETS:
    query = urlencode({"where": "date_heure >= date'2019-01-01'"})
    with urlopen(f"{BASE}/{name}/exports/parquet?{query}", timeout=300) as response:
        content = response.read()
    Path(f"data/raw/{name}.parquet").write_bytes(content)
    print(name, len(content), "bytes")
