#!/bin/bash
# Enrich all major collections sequentially
# Run this after lumi-pro completes

echo "🚀 Starting Multi-Collection AI Enrichment"
echo "=========================================="
echo ""

# Collections to enrich (in priority order)
COLLECTIONS=("lumi-flex" "lumi-arc" "lumi-indoor" "lumi-outdoor" "lumi-deco")

for COLLECTION in "${COLLECTIONS[@]}"; do
    echo ""
    echo "================================================"
    echo "Starting enrichment for: $COLLECTION"
    echo "================================================"
    
    python /app/backend/ai_enrich_collection.py \
        --collection "$COLLECTION" \
        --batch-size 100 \
        --parents-only
    
    EXIT_CODE=$?
    
    if [ $EXIT_CODE -eq 0 ]; then
        echo "✅ $COLLECTION enrichment completed successfully"
    else
        echo "❌ $COLLECTION enrichment failed with exit code $EXIT_CODE"
        echo "   Continuing to next collection..."
    fi
    
    echo ""
    sleep 5  # Brief pause between collections
done

echo ""
echo "✅ All collections enrichment complete!"
echo ""

# Final summary
python3 << 'PYEOF'
from pymongo import MongoClient
client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

print("="*60)
print("FINAL ENRICHMENT SUMMARY")
print("="*60)

collections = ["lumi-pro", "lumi-flex", "lumi-arc", "lumi-indoor", "lumi-outdoor", "lumi-deco"]

for col in collections:
    total = db.products.count_documents({'collection_slug': col, 'merged_flat_products': True})
    cct = db.products.count_documents({
        'collection_slug': col,
        'merged_flat_products': True,
        'cct_options': {'$type': 'array', '$ne': []}
    })
    colors = db.products.count_documents({
        'collection_slug': col,
        'merged_flat_products': True,
        'colors': {'$type': 'array', '$ne': []}
    })
    
    if total > 0:
        print(f"\n{col.upper()}: {total} products")
        print(f"  CCT: {cct}/{total} ({cct/total*100:.1f}%)")
        print(f"  Colors: {colors}/{total} ({colors/total*100:.1f}%)")

PYEOF
