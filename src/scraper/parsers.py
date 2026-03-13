"""Parsing logic for listing and product detail pages."""
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from .utils import clean_text, parse_price, normalize_url


def parse_categories(html: str, base_url: str) -> List[Dict]:
    """
    Parse main catalog page and extract categories with links.
    Discovers categories from navigation menu.
    Returns list of dicts with: name, url
    """
    soup = BeautifulSoup(html, 'html.parser')
    categories = []
    
    # Find the nav area with category links (side-menu or primary nav)
    nav_panel = soup.find('div', class_='side-menu')
    if not nav_panel:
        nav_panel = soup.find('nav')
    if not nav_panel:
        nav_panel = soup.find('ul', class_='nav')
    
    if not nav_panel:
        return categories
    
    # Extract category links, filtering out duplicates
    seen_urls = set()
    for link in nav_panel.find_all('a', recursive=True):
        text = clean_text(link.get_text())
        href = link.get('href')
        
        if text and href:
            full_url = normalize_url(href, base_url)
            if full_url not in seen_urls:
                seen_urls.add(full_url)
                categories.append({
                    'name': text,
                    'url': full_url
                })
    
    return categories


def parse_subcategories(html: str, base_url: str) -> List[Dict]:
    """
    Parse category page and extract subcategories.
    Discovers subcategory links from all navigation areas.
    Returns list of dicts with: name, url
    """
    soup = BeautifulSoup(html, 'html.parser')
    subcategories = []
    
    # Find subcategory links on category pages
    nav_panel = soup.find('div', class_='side-menu')
    if not nav_panel:
        nav_panel = soup.find('nav')
    if not nav_panel:
        nav_panel = soup.find('ul', class_='nav')
    
    if not nav_panel:
        return subcategories
    
    # Extract subcategory links, filtering out duplicates
    seen_urls = set()
    for link in nav_panel.find_all('a', recursive=True):
        text = clean_text(link.get_text())
        href = link.get('href')
        
        if text and href:
            full_url = normalize_url(href, base_url)
            if full_url not in seen_urls:
                seen_urls.add(full_url)
                subcategories.append({
                    'name': text,
                    'url': full_url
                })
    
    return subcategories


def parse_products_listing(html: str, base_url: str, category: str = "", subcategory: str = "") -> List[Dict]:
    """
    Parse product listing page and extract product links and basic info.
    Returns list of dicts with: title, price, product_url, category, subcategory, page_number
    """
    soup = BeautifulSoup(html, 'html.parser')
    products = []
    
    # Find product containers
    product_containers = soup.find_all('div', class_='product')
    
    for container in product_containers:
        try:
            # Get title
            title_elem = container.find('h2')
            title = clean_text(title_elem.get_text()) if title_elem else ""
            
            # Get product link
            link_elem = container.find('a')
            product_url = ""
            if link_elem and link_elem.get('href'):
                product_url = normalize_url(link_elem.get('href'), base_url)
            
            # Get price
            price_elem = container.find('h4')
            price_text = price_elem.get_text() if price_elem else ""
            price = parse_price(price_text)
            
            if title and product_url:
                products.append({
                    'title': title,
                    'price': price,
                    'product_url': product_url,
                    'category': category,
                    'subcategory': subcategory,
                    'description': "",
                    'review_count': 0,
                    'image_url': "",
                    'specification': ""
                })
        except Exception as e:
            print(f"Error parsing product container: {e}")
            continue
    
    return products


def parse_product_detail(html: str, base_url: str) -> Dict:
    """
    Parse product detail page and extract rich information.
    Extracts: description, image_url, specification, review_count
    Returns dict with all extracted details.
    """
    soup = BeautifulSoup(html, 'html.parser')
    details = {
        'description': "",
        'image_url': "",
        'specification': "",
        'review_count': 0
    }
    
    try:
        # Get product image - try multiple selectors
        img_elem = soup.find('img', class_='productImage')
        if not img_elem:
            img_elem = soup.find('img', class_='product-image')
        if not img_elem:
            img_elem = soup.find('img', {'data-product': True})
        
        if img_elem and img_elem.get('src'):
            details['image_url'] = normalize_url(img_elem.get('src'), base_url)
        
        # Get description - try main content areas
        desc_elem = soup.find('p', class_='description')
        if not desc_elem:
            desc_elem = soup.find('div', class_='description')
        if not desc_elem:
            desc_elem = soup.find('p')
        
        if desc_elem:
            details['description'] = clean_text(desc_elem.get_text())
        
        # Get review count / ratings
        review_elem = soup.find('p', class_='review-count')
        if not review_elem:
            review_elem = soup.find(string=lambda text: text and 'review' in text.lower())
        
        if review_elem:
            text = review_elem.get_text() if hasattr(review_elem, 'get_text') else str(review_elem)
            import re
            match = re.search(r'\d+', text)
            if match:
                details['review_count'] = int(match.group())
        
        # Get specification - try multiple approaches
        spec_elem = soup.find(string=lambda text: text and 'avail' in text.lower())
        if spec_elem:
            parent = spec_elem.parent
            if parent:
                details['specification'] = clean_text(parent.get_text())
        
        if not details['specification']:
            spec_elem = soup.find('div', class_='specification')
            if spec_elem:
                details['specification'] = clean_text(spec_elem.get_text())
        
    except Exception as e:
        print(f"Error parsing product detail: {e}")
    
    return details


def parse_pagination(html: str, base_url: str) -> Optional[str]:
    """
    Parse product listing page and extract next page URL.
    Returns URL of next page or None if no next page.
    """
    try:
        soup = BeautifulSoup(html, 'html.parser')
        
        # Find pagination links
        pagination = soup.find('ul', class_='pagination')
        if not pagination:
            return None
        
        # Look for next page link
        next_link = pagination.find('a', {'aria-label': 'Next'})
        if not next_link:
            # Try alternative next button
            for link in pagination.find_all('a'):
                if 'next' in link.get_text().lower():
                    next_link = link
                    break
        
        if next_link and next_link.get('href'):
            return normalize_url(next_link.get('href'), base_url)
    
    except Exception as e:
        print(f"Error parsing pagination: {e}")
    
    return None
