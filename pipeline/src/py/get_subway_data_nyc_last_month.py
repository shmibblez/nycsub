import datetime
import asyncio

from py.file_helpers import download_and_extract_subway_data_nyc_csv

async def get_subway_data_nyc_last_month(max_concurrent: int = 4):
    now = datetime.datetime.now()
    if (now.day == 1):
        """
        if first, get 2 months ago
        """
        month = now.month - 2 if now.month > 2 else 12 - (2 - now.month)
        year = now.year if now.month > 2 else now.year - 1
    else:
        """
        if not first, get prev month
        """
        month = now.month - 1 if now.month > 1 else 12
        year = now.year if now.month > 1 else now.year - 1
        
    MM = str(month).zfill(2)
    YYYY = str(year)
    
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def bounded_download(YYYY, MM, DD):
        async with semaphore:
            try:
                return await download_and_extract_subway_data_nyc_csv(YYYY, MM, DD)
            except Exception as e:
                print(f"Failed to download archive for {YYYY}-{MM}-{DD}: {e}")

    tasks = [asyncio.create_task(bounded_download(YYYY, MM, str(day).zfill(2))) for day in range(1, 32)]
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(get_subway_data_nyc_last_month())