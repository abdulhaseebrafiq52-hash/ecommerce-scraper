# E-Commerce Web Scraper

A Python-based web scraper for the static e-commerce website using Beautiful Soup, requests, and Python's uv package manager.

## Project Purpose

This project scrapes a structured e-commerce website, navigating through:
- Categories and subcategories
- Paginated product listing pages
- Individual product detail pages

The scraper extracts and enriches product data, then exports results to CSV files for analysis.

## Setup Instructions

### Prerequisites
- Python 3.9+
- Git
- uv package manager (https://github.com/astral-sh/uv)

### Installation

1. **Clone or initialize the repository:**
   ```bash
   cd project-directory
   git clone <repo-url>
   ```

2. **Set up Python environment with uv:**
   ```bash
   uv sync
   ```
   This command automatically creates a virtual environment and installs all dependencies from `pyproject.toml`.

3. **Verify installation:**
   ```bash
   uv python --version
   ```

## Running the Scraper

### Execute the scraper:
```bash
uv run src/main.py
```

This will:
1. Start from the main catalog page
2. Discover all categories
3. For each category, discover subcategories
4. Traverse paginated product listings
5. Visit each product detail page for enrichment
6. Extract and clean product data
7. Export results to `data/products.csv` and `data/category_summary.csv`

### Output Files

#### products.csv
Complete product-level dataset with columns:
- `category` - Product category
- `subcategory` - Product subcategory
- `product_title` - Product name
- `price` - Product price (numeric)
- `product_url` - Full product URL
- `image_url` - Product image URL
- `description` - Product description
- `review_count` - Number of reviews
- `specification` - Product specification/detail

#### category_summary.csv
Summary report by subcategory with columns:
- `subcategory` - Subcategory name
- `total_products` - Number of unique products
- `avg_price` - Average price in subcategory
- `min_price` - Minimum price
- `max_price` - Maximum price
- `missing_descriptions` - Count of products without description
- `duplicates_removed` - Total duplicate records removed

## Project Structure

```
project/
├── pyproject.toml           # Project metadata and dependencies
├── README.md                # This file
├── data/                    # Output CSV files
│   ├── products.csv
│   └── category_summary.csv
├── src/                     # Source code
│   ├── __init__.py
│   ├── main.py             # Entry point
│   └── scraper/            # Scraper modules
│       ├── __init__.py
│       ├── crawler.py      # Site crawling logic
│       ├── parsers.py      # HTML parsing logic
│       ├── exporters.py    # CSV export logic
│       └── utils.py        # Utility functions
└── tests/                   # Test directory
```

## Git Branching Workflow

This project follows a structured branching strategy:

### Branches Created
1. **main** - Production-ready code
2. **dev** - Development integration branch
3. **feature/catalog-navigation** - Category/subcategory discovery
4. **feature/product-details** - Product detail page scraping
5. **fix/url-resolution** - URL joining and relative link handling
6. **fix/deduplication** - Duplicate product removal

### Merge Workflow
```
feature/catalog-navigation ─┐
                            ├─> dev ──> main
feature/product-details  ───┤
                            ├─> dev ──> main
fix/url-resolution       ────┤
                            └─> dev ──> main
fix/deduplication
```

## Key Features

### 1. Multi-Page Crawling
- Automatically traverses paginated listing pages
- Respects pagination limits to avoid infinite loops
- Tracks visited URLs to prevent duplicate requests

### 2. Category and Subcategory Traversal
- Dynamically discovers categories from main page
- Discovers subcategories from each category page
- No hardcoded category paths

### 3. Detail Page Scraping
- Visits each product detail page
- Extracts rich product information
- Enriches listing data with additional details

### 4. URL Resolution
- Correctly resolves relative URLs to absolute
- Handles nested links and pagination
- Uses `urllib.parse.urljoin` for robust URL joining

### 5. Deduplication
- Removes duplicate products based on product URL
- Maintains order of first occurrence
- Tracks duplicates removed in summary report

### 6. Data Cleaning
- Normalizes whitespace in text fields
- Converts prices to numeric format
- Handles missing/empty fields safely
- Cleans HTML entities and formatting

### 7. Error Handling
- Graceful handling of missing fields
- Continues scraping if individual pages fail
- Safe HTTP requests with timeout
- Exception handling in all parsing functions

## Assumptions

1. **Site Structure**: The target site maintains consistent HTML structure for:
   - Category navigation (side menu)
   - Product listings (product containers)
   - Pagination elements
   - Product detail pages

2. **Price Format**: Prices are in a recognizable format (e.g., "$19.99")

3. **Page Limits**: Pagination is limited to 10 pages per subcategory to avoid excessive crawling

4. **Session Persistence**: Single requests.Session object maintains cookies and headers across requests

5. **Product Links**: Product links are discoverable from listing pages

## Limitations

1. **Static Content Only**: Does not handle JavaScript-rendered content (no Selenium/Playwright)

2. **No JavaScript Execution**: Only parses static HTML

3. **Pagination Limit**: Limited to 10 pages per subcategory to avoid infinite loops and excessive bandwidth

4. **Timeout**: Individual requests timeout after 10 seconds

5. **No Retry Logic**: Failed requests are not retried; scraping continues with next page

6. **Rate Limiting**: No built-in delay between requests (assumes responsible use of public site)

7. **Scope**: Focuses on static content extraction; does not interact with forms or dynamic features

## Technical Details

### Dependencies
- **requests** >= 2.31.0 - HTTP client for fetching pages
- **beautifulsoup4** >= 4.12.0 - HTML parsing and element extraction
- **Python** >= 3.9 - Runtime

### Key Functions

#### crawler.py
- `EcommerceCrawler.crawl()` - Main entry point for crawling
- `_crawl_category()` - Process single category
- `_crawl_subcategory()` - Process paginated subcategory listings
- `_enrich_product()` - Fetch and extract product detail data
- `_fetch_page()` - Safe HTTP request wrapper

#### parsers.py
- `parse_categories()` - Extract category links
- `parse_subcategories()` - Extract subcategory links
- `parse_products_listing()` - Extract product info from listing page
- `parse_product_detail()` - Extract details from product page
- `parse_pagination()` - Find next page link

#### exporters.py
- `export_products_csv()` - Write products.csv with all product data
- `export_category_summary_csv()` - Write category summary with statistics

#### utils.py
- `normalize_url()` - Join relative/absolute URLs
- `clean_text()` - Normalize text (whitespace, etc.)
- `parse_price()` - Convert price string to float
- `deduplicate_products()` - Remove duplicate entries
- `safe_request()` - Wrapper for safe HTTP requests

## Example Usage

```bash
# Clone and setup
git clone <repo-url>
cd project
uv sync

# Run scraper
uv run src/main.py

# View results
ls data/
```

## Troubleshooting

**Issue**: "ModuleNotFoundError: No module named 'requests'"
- **Solution**: Run `uv sync` to install dependencies

**Issue**: No output files generated
- **Solution**: Check console output for errors; verify network connectivity to target site

**Issue**: CSV files have missing data
- **Solution**: This is expected if pages have unexpected structure; check error messages

## Contributing

This is a student project demonstrating web scraping concepts. Future improvements could include:
- Retry logic with exponential backoff
- Configurable request delays
- Support for JavaScript-heavy sites
- Parallel crawling of subcategories
- Database export option (SQLite)
- Web UI for configuring scrape

## License

Educational project - Use for learning purposes.

## Author

Created as part of web scraping coursework.

---

**Last Updated**: 2026-03-13
