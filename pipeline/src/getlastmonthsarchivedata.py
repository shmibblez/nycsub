import io
import tarfile
import urllib.request
from pathlib import Path


def download_and_extract_subway_data_nyc_csv(YYYY: str, MM: str, DD: str) -> Path:
    dest_dir = Path(__file__).resolve().parent.parent / "raw" / "subway_data_nyc"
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

    return dest_dir


if __name__ == "__main__":
    out = download_and_extract_subway_data_nyc_csv("2026", "12", "01")
    print("Extracted to:", out)
