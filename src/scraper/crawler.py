"""Web crawler for discovering site structure and collecting product data."""
import requests
from typing import List, Dict, Optional
from .parsers import (
    parse_categories, parse_subcategories, parse_products_listing,
    parse_product_detail, parse_pagination
)
from .utils import safe_request


class EcommerceCrawler:
    """Crawler for e-commerce static site."""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.visited_urls = set()
        self.all_products = []
    
    def crawl(self) -> List[Dict]:
        """
        Main crawl method: discover categories, subcategories, and products.
        Returns list of all collected products with enriched data.
        """
        print("Starting crawl...")
        
        # Step 1: Get main catalog page
        catalog_html = self._fetch_page(self.base_url)
        if not catalog_html:
            return []
        
        # Step 2: Find categories
        categories = parse_categories(catalog_html, self.base_url)
        print(f"Found {len(categories)} categories")
        
        if not categories:
            # If no categories found, try visiting known ones
            categories = [
                {'name': 'Computers', 'url': self.base_url + '/computers'},
                {'name': 'Phones', 'url': self.base_url + '/phones'}
            ]
        
        # Step 3: For each category, find subcategories and products
        for category in categories:
            self._crawl_category(category)
        
        print(f"Total products collected: {len(self.all_products)}")
        return self.all_products
    
    def _crawl_category(self, category: Dict) -> None:
        """
        Crawl a category: discover subcategories and products.
        """
        category_name = category.get('name', '')
        category_url = category.get('url', '')
        
        print(f"\nCrawling category: {category_name}")
        
        category_html = self._fetch_page(category_url)
        if not category_html:
            return
        
        # Find subcategories
        subcategories = parse_subcategories(category_html, self.base_url)
        print(f"  Found {len(subcategories)} subcategories")
        
        if not subcategories:
            # If no subcategories, treat category as listing page
            print(f"  No subcategories found, treating {category_name} as listing")
            self._crawl_listing(category_url, category_name, category_name)
        else:
            # Crawl each subcategory
            for subcat in subcategories:
                self._crawl_subcategory(category_name, subcat)
    
    def _crawl_subcategory(self, category_name: str, subcategory: Dict) -> None:
        """
        Crawl a subcategory: traverse paginated product listings and detail pages.
        """
        subcat_name = subcategory.get('name', '')
        subcat_url = subcategory.get('url', '')
        
        print(f"    Crawling subcategory: {subcat_name}")
        self._crawl_listing(subcat_url, category_name, subcat_name)
    
    def _crawl_listing(self, listing_url: str, category_name: str, subcat_name: str) -> None:
        """
        Crawl a listing page with pagination.
        """
        page_num = 1
        current_url = listing_url
        
        # Traverse paginated listing pages
        while current_url and page_num <= 10:  # Limit pages
            print(f"      Page {page_num}: {current_url}")
            
            page_html = self._fetch_page(current_url)
            if not page_html:
                break
            
            # Extract products from this page
            products = parse_products_listing(
                page_html, 
                self.base_url,
                category=category_name,
                subcategory=subcat_name
            )
            
            print(f"        Found {len(products)} products")
            
            # Enrich each product with detail page data
            for product in products:
                self._enrich_product(product)
                self.all_products.append(product)
            
            # Find next page
            next_url = parse_pagination(page_html, self.base_url)
            
            if next_url and next_url not in self.visited_urls:
                current_url = next_url
                page_num += 1
            else:
                break
    
    def _enrich_product(self, product: Dict) -> None:
        """
        Visit product detail page and enrich product data.
        Adds: description, image_url, specification, review_count
        """
        product_url = product.get('product_url', '')
        if not product_url:
            return
        
        detail_html = self._fetch_page(product_url)
        if not detail_html:
            return
        
        details = parse_product_detail(detail_html, self.base_url)
        product.update(details)
    
    def _fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch a page and return HTML content.
        Handles errors gracefully.
        """
        if url in self.visited_urls:
            return None
        
        self.visited_urls.add(url)
        
        response = safe_request(self.session, url)
        if response:
            return response.text
        
        return None

