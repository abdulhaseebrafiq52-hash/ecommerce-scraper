"""Parsing logic for listing and product detail pages."""
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from .utils import clean_text, parse_price, normalize_url


def parse_categories(html: str, base_url: str) -> List[Dict]:
    """
    Parse main catalog page and extract categories with links.
    Looks for category links in navigation areas.
    """
    soup = BeautifulSoup(html, 'html.parser')
    categories = []
    seen_urls = set()
    
    # Find all links that look like category links
    for link in soup.find_all('a'):
        href = link.get('href', '')
        text = clean_text(link.get_text())
        
        # Filter for category-like links (e.g., /computers, /phones)
        if href and '/static/' in href and not '/product/' in href:
            if '/static/computers' in href or '/static/phones' in href:
                full_url = normalize_url(href, base_url)
                if full_url not in seen_urls and text:
                    seen_urls.add(full_url)
                    categories.append({'name': text, 'url': full_url})
    
    return categories


def parse_subcategories(html: str, base_url: str) -> List[Dict]:
    """
    Parse category page and extract subcategories.
    """
    soup = BeautifulSoup(html, 'html.parser')
    subcategories = []
    seen_urls = set()
    
    # Find subcategory links (nested category paths)
    for link in soup.find_all('a'):
        href = link.get('href', '')
        text = clean_text(link.get_text())
        
        # Filter for subcategory-like links (e.g., /laptops, /tablets in /computers)
        if href and '/static/' in href and not '/product/' in href:
            # Check if it's a subcategory (has / after /static/)
            if href.count('/') > 4:  # /test-sites/e-commerce/static/computers/laptops = 6 slashes
                full_url = normalize_url(href, base_url)
                if full_url not in seen_urls and text:
                    seen_urls.add(full_url)
                    subcategories.append({'name': text, 'url': full_url})
    
    return subcategories


def parse_products_listing(html: str, base_url: str, category: str = "", subcategory: str = "") -> List[Dict]:
    """
    Parse product listing page and extract product links and basic info.
    """
    soup = BeautifulSoup(html, 'html.parser')
    products = []
    
    # Find product containers - they're in div.card.thumbnail
    product_containers = soup.find_all('div', class_='thumbnail')
    
    for container in product_containers:
        try:
            # Get title from a.title link
            link_elem = container.find('a', class_='title')
            if not link_elem:
                link_elem = container.find('a', href=lambda x: x and '/product/' in str(x))
            
            if not link_elem:
                continue
            
            title = clean_text(link_elem.get_text())
            product_url = normalize_url(link_elem.get('href'), base_url)
            
            # Get price from span[itemprop="price"]
            price_elem = container.find('span', {'itemprop': 'price'})
            price_text = price_elem.get_text() if price_elem else ""
            price = parse_price(price_text)
            
            # Get description
            description = ""
            desc_elem = container.find('p', class_='description')
            if desc_elem:
                description = clean_text(desc_elem.get_text())
            
            # Get image
            image_url = ""
            img_elem = container.find('img')
            if img_elem and img_elem.get('src'):
                image_url = normalize_url(img_elem.get('src'), base_url)
            
            # Get review count
            review_count = 0
            review_elem = container.find(string=lambda text: text and 'review' in str(text).lower())
            if review_elem:
                import re
                match = re.search(r'\d+', str(review_elem))
                if match:
                    review_count = int(match.group())
            
            if title and product_url:
                products.append({
                    'title': title,
                    'price': price,
                    'product_url': product_url,
                    'category': category,
                    'subcategory': subcategory,
                    'description': description,
                    'review_count': review_count,
                    'image_url': image_url,
                    'specification': ""
                })
        except Exception as e:
            print(f"Error parsing product container: {e}")
            continue
    
    return products


def parse_product_detail(html: str, base_url: str) -> Dict:
    """
    Parse product detail page and extract rich information.
    """
    soup = BeautifulSoup(html, 'html.parser')
    details = {
        'description': "",
        'image_url': "",
        'specification': "",
        'review_count': 0
    }
    
    try:
        # Get product image
        img_elem = soup.find('img', class_='productImage')
        if not img_elem:
            img_elem = soup.find('img')
        
        if img_elem and img_elem.get('src'):
            details['image_url'] = normalize_url(img_elem.get('src'), base_url)
        
        # Get description - first paragraph
        desc_elem = soup.find('p')
        if desc_elem:
            details['description'] = clean_text(desc_elem.get_text())
        
        # Get review count
        review_elem = soup.find(string=lambda text: text and 'review' in text.lower())
        if review_elem:
            import re
            text = review_elem if isinstance(review_elem, str) else review_elem.get_text()
            match = re.search(r'\d+', str(text))
            if match:
                details['review_count'] = int(match.group())
        
        # Get specification (availability or similar)
        spec_elem = soup.find(string=lambda text: text and 'in stock' in str(text).lower())
        if spec_elem:
            parent = spec_elem.parent if hasattr(spec_elem, 'parent') else None
            if parent:
                details['specification'] = clean_text(parent.get_text())
        
    except Exception as e:
        print(f"Error parsing product detail: {e}")
    
    return details


def parse_pagination(html: str, base_url: str) -> Optional[str]:
    """
    Parse product listing page and extract next page URL.
    Returns next page URL or None if no next page.
    """
    try:
        soup = BeautifulSoup(html, 'html.parser')
        import re
        
        # Try to find "Next" link
        for link in soup.find_all('a'):
            text = link.get_text().strip().lower()
            href = link.get('href', '')
            
            if ('next' in text or '»' in link.get_text()) and href:
                return normalize_url(href, base_url)
        
        # Alternative: check if we're on a page and increment it
        current_page_match = re.search(r'[\?&]page=(\d+)', str(soup))
        if current_page_match:
            # Look for a link with page=N+1
            current_page = int(current_page_match.group(1))
            next_page = current_page + 1
            
            for link in soup.find_all('a'):
                href = link.get('href', '')
                if f'page={next_page}' in href:
                    return normalize_url(href, base_url)
        
    except Exception as e:
        print(f"Error parsing pagination: {e}")
    
    return None

