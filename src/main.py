"""Main entry point for the e-commerce scraper."""
import os
from pathlib import Path
from scraper import EcommerceCrawler, export_products_csv, export_category_summary_csv


def main():
    """Run the scraper."""
    # Configuration
    BASE_URL = "https://webscraper.io/test-sites/e-commerce/static"
    DATA_DIR = Path(__file__).parent.parent / "data"
    
    # Create data directory if it doesn't exist
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("E-Commerce Web Scraper")
    print("=" * 60)
    print(f"Target URL: {BASE_URL}")
    print(f"Output directory: {DATA_DIR}")
    print()
    
    # Initialize crawler
    crawler = EcommerceCrawler(BASE_URL)
    
    # Run crawler
    products = crawler.crawl()
    
    if not products:
        print("No products scraped. Exiting.")
        return
    
    # Export to CSV
    products_csv = DATA_DIR / "products.csv"
    summary_csv = DATA_DIR / "category_summary.csv"
    
    export_products_csv(products, str(products_csv))
    export_category_summary_csv(products, str(summary_csv))
    
    print()
    print("=" * 60)
    print("Scraping Complete!")
    print("=" * 60)
    print(f"Products CSV: {products_csv}")
    print(f"Summary CSV: {summary_csv}")
    print()


if __name__ == "__main__":
    main()
