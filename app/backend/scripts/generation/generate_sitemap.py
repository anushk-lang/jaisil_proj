"""
Generate XML Sitemap for LUMIBRIGHT Website
Creates comprehensive sitemap including all pages: collections, applications, products, projects, news
"""

from pymongo import MongoClient
import os
from datetime import datetime

BASE_URL = "https://flipbook-gallery-1.preview.emergentagent.com"

def generate_sitemap():
    """Generate XML sitemap from database content"""
    client = MongoClient(os.environ.get('MONGO_URL'))
    db = client['lumibright_cms']
    
    sitemap_entries = []
    
    # Static pages - highest priority
    static_pages = [
        ('', '1.0', 'daily'),  # Homepage
        ('/collections', '0.9', 'weekly'),
        ('/applications', '0.9', 'weekly'),
        ('/products/catalog', '0.9', 'daily'),
        ('/projects', '0.8', 'weekly'),
        ('/news', '0.7', 'weekly'),
        ('/downloads', '0.7', 'monthly'),
        ('/company', '0.6', 'monthly'),
        ('/contact', '0.6', 'monthly'),
    ]
    
    for url, priority, changefreq in static_pages:
        sitemap_entries.append({
            'loc': f"{BASE_URL}{url}",
            'priority': priority,
            'changefreq': changefreq,
            'lastmod': datetime.now().strftime('%Y-%m-%d')
        })
    
    # Collection pages
    collections = db.brands.find({}, {'slug': 1, '_id': 0})
    for col in collections:
        sitemap_entries.append({
            'loc': f"{BASE_URL}/collections/{col['slug']}",
            'priority': '0.8',
            'changefreq': 'weekly',
            'lastmod': datetime.now().strftime('%Y-%m-%d')
        })
    
    # Application pages
    applications = db.applications.find({}, {'slug': 1, '_id': 0})
    for app in applications:
        sitemap_entries.append({
            'loc': f"{BASE_URL}/applications/{app['slug']}",
            'priority': '0.8',
            'changefreq': 'weekly',
            'lastmod': datetime.now().strftime('%Y-%m-%d')
        })
    
    # Product pages
    products = db.products.find({}, {'slug': 1, '_id': 0})
    for product in products:
        sitemap_entries.append({
            'loc': f"{BASE_URL}/product/{product['slug']}",
            'priority': '0.7',
            'changefreq': 'monthly',
            'lastmod': datetime.now().strftime('%Y-%m-%d')
        })
    
    # Project pages
    projects = db.projects.find({}, {'slug': 1, '_id': 0})
    for project in projects:
        sitemap_entries.append({
            'loc': f"{BASE_URL}/projects/{project['slug']}",
            'priority': '0.6',
            'changefreq': 'monthly',
            'lastmod': datetime.now().strftime('%Y-%m-%d')
        })
    
    # News pages
    news_items = db.news.find({}, {'slug': 1, '_id': 0})
    for news in news_items:
        sitemap_entries.append({
            'loc': f"{BASE_URL}/news/{news['slug']}",
            'priority': '0.5',
            'changefreq': 'monthly',
            'lastmod': datetime.now().strftime('%Y-%m-%d')
        })
    
    # Generate XML
    xml_content = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml_content += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    for entry in sitemap_entries:
        xml_content += '  <url>\n'
        xml_content += f'    <loc>{entry["loc"]}</loc>\n'
        xml_content += f'    <lastmod>{entry["lastmod"]}</lastmod>\n'
        xml_content += f'    <changefreq>{entry["changefreq"]}</changefreq>\n'
        xml_content += f'    <priority>{entry["priority"]}</priority>\n'
        xml_content += '  </url>\n'
    
    xml_content += '</urlset>'
    
    # Write sitemap
    sitemap_path = '/app/frontend/public/sitemap.xml'
    with open(sitemap_path, 'w') as f:
        f.write(xml_content)
    
    print(f"✅ Sitemap generated: {sitemap_path}")
    print(f"📊 Total URLs: {len(sitemap_entries)}")
    print(f"   • Static pages: {len(static_pages)}")
    print(f"   • Collections: {db.brands.count_documents({})}")
    print(f"   • Applications: {db.applications.count_documents({})}")
    print(f"   • Products: {db.products.count_documents({})}")
    print(f"   • Projects: {db.projects.count_documents({})}")
    print(f"   • News: {db.news.count_documents({})}")
    
    client.close()

if __name__ == '__main__':
    generate_sitemap()
