"""Export scraped data to CSV files."""
import csv
from typing import List, Dict
from collections import defaultdict
from .utils import deduplicate_products


def export_products_csv(products: List[Dict], output_path: str) -> int:
    """
    Export products to products.csv.
    Returns number of products exported.
    """
    # Deduplicate products
    products = deduplicate_products(products)
    
    if not products:
        print("No products to export")
        return 0
    
    # Define CSV columns
    fieldnames = [
        'category',
        'subcategory',
        'product_title',
        'price',
        'product_url',
        'image_url',
        'description',
        'review_count',
        'specification'
    ]
    
    try:
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for product in products:
                row = {
                    'category': product.get('category', ''),
                    'subcategory': product.get('subcategory', ''),
                    'product_title': product.get('title', ''),
                    'price': product.get('price', ''),
                    'product_url': product.get('product_url', ''),
                    'image_url': product.get('image_url', ''),
                    'description': product.get('description', ''),
                    'review_count': product.get('review_count', 0),
                    'specification': product.get('specification', '')
                }
                writer.writerow(row)
        
        print(f"Exported {len(products)} products to {output_path}")
        return len(products)
    
    except Exception as e:
        print(f"Error exporting products: {e}")
        return 0


def export_category_summary_csv(products: List[Dict], output_path: str) -> int:
    """
    Export category summary to category_summary.csv.
    Includes: subcategory, total products, avg price, min price, max price,
    missing descriptions count, duplicates removed count.
    Returns number of summary rows exported.
    """
    # Count duplicates before dedup
    deduped = deduplicate_products(products)
    duplicates_removed = len(products) - len(deduped)
    
    # Group by subcategory
    subcat_data = defaultdict(lambda: {
        'products': [],
        'prices': []
    })
    
    for product in deduped:
        subcat = product.get('subcategory', 'Unknown')
        subcat_data[subcat]['products'].append(product)
        
        price = product.get('price')
        if price is not None:
            subcat_data[subcat]['prices'].append(float(price))
    
    # Build summary rows
    rows = []
    for subcat, data in sorted(subcat_data.items()):
        products_list = data['products']
        prices = data['prices']
        
        total_products = len(products_list)
        missing_descriptions = sum(1 for p in products_list if not p.get('description'))
        
        avg_price = sum(prices) / len(prices) if prices else 0
        min_price = min(prices) if prices else 0
        max_price = max(prices) if prices else 0
        
        rows.append({
            'subcategory': subcat,
            'total_products': total_products,
            'avg_price': round(avg_price, 2),
            'min_price': round(min_price, 2),
            'max_price': round(max_price, 2),
            'missing_descriptions': missing_descriptions,
            'duplicates_removed': duplicates_removed if subcat == list(subcat_data.keys())[0] else 0
        })
    
    # Write CSV
    fieldnames = [
        'subcategory',
        'total_products',
        'avg_price',
        'min_price',
        'max_price',
        'missing_descriptions',
        'duplicates_removed'
    ]
    
    try:
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        
        print(f"Exported category summary to {output_path}")
        return len(rows)
    
    except Exception as e:
        print(f"Error exporting category summary: {e}")
        return 0
