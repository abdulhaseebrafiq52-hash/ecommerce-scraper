"""Utility functions for the scraper."""
import re
from typing import Optional
from urllib.parse import urljoin


def normalize_url(url: str, base_url: str) -> str:
    """
    Join a relative or absolute URL with base URL.
    Handles URL resolution correctly for all cases.
    - Absolute URLs are returned as-is
    - Relative URLs are joined with base URL
    - Fragment identifiers are preserved
    """
    if not url:
        return ""
    
    url = str(url).strip()
    
    # Handle empty or fragment-only URLs
    if url.startswith('#'):
        return base_url + url
    
    # Handle protocol-relative URLs
    if url.startswith('//'):
        return 'https:' + url
    
    # Use urljoin for proper URL joining
    result = urljoin(base_url, url)
    
    return result


def clean_text(text: Optional[str]) -> str:
    """
    Clean and normalize text fields.
    Handles None, empty strings, and whitespace.
    """
    if not text:
        return ""
    text = str(text).strip()
    text = re.sub(r'\s+', ' ', text)
    return text


def parse_price(price_str: Optional[str]) -> Optional[float]:
    """
    Parse price string and convert to float.
    Extracts numeric value from price string like "$19.99".
    """
    if not price_str:
        return None
    
    try:
        price_str = clean_text(price_str)
        # Extract numbers and decimal point
        match = re.search(r'[\d.]+', price_str)
        if match:
            return float(match.group())
    except (ValueError, AttributeError):
        pass
    
    return None


def deduplicate_products(products: list) -> list:
    """
    Remove duplicate products based on product URL.
    Maintains order of first occurrence.
    """
    seen_urls = set()
    deduped = []
    
    for product in products:
        url = product.get('product_url', '')
        if url and url not in seen_urls:
            seen_urls.add(url)
            deduped.append(product)
    
    return deduped


def safe_request(session, url: str, timeout: int = 10) -> Optional[object]:
    """
    Make a safe HTTP request with error handling.
    Returns response object or None if failed.
    """
    try:
        response = session.get(url, timeout=timeout)
        response.raise_for_status()
        return response
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None
