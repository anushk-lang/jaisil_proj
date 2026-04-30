#!/usr/bin/env python3
from pymongo import MongoClient
import os
import json

# Direct connection without dotenv in script
client = MongoClient("mongodb://localhost:27017")
db = client['lumibright_cms']

# Get one product to see its structure
product = db.products.find_one()
if product:
    # Remove _id for cleaner output
    product.pop('_id', None)
    
    print("Full product sample (first 2000 chars):")
    product_str = json.dumps(product, indent=2, default=str)
    print(product_str[:2000])
    print("\n... (truncated)")
    
    print(f"\n\nProduct has {len(product.get('variants', []))} variants")
    
    if product.get('variants'):
        print("\nFirst variant sample:")
        print(json.dumps(product['variants'][0], indent=2, default=str))
