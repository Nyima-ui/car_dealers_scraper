import asyncio
from loader.loader import load_csv_excel
from extractor.scraper import main


if __name__ == "__main__":
    asyncio.run(main())
