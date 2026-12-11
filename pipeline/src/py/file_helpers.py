import io
import tarfile
import urllib.request
from pathlib import Path


async def download_and_extract_subway_data_nyc_csv(YYYY: str, MM: str, DD: str):
    dest_dir = Path(__file__).resolve().parent.parent / "raw"
    trips_file = dest_dir / f"subwaydatanyc_{YYYY}-{MM}-{DD}_trips.csv"
    # if already downloaded skip
    if trips_file.exists():
        return dest_dir

    url = f"https://subwaydata.nyc/data/subwaydatanyc_{YYYY}-{MM}-{DD}_csv.tar.xz"
    dest_dir.mkdir(parents=True, exist_ok=True)

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
    )

    with urllib.request.urlopen(req) as response:
        tar_bytes = io.BytesIO(response.read())

    with tarfile.open(fileobj=tar_bytes, mode="r:xz") as tf:
        tf.extractall(dest_dir)