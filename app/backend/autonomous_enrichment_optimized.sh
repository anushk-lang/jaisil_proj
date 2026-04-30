#!/bin/bash
# Optimized autonomous enrichment for all collections
# Runs overnight with intelligent batching and progress logging

MAIN_LOG="/tmp/autonomous_enrichment_main.log"
PROGRESS_LOG="/tmp/autonomous_enrichment_progress.log"

echo "🚀 AUTONOMOUS MULTI-COLLECTION ENRICHMENT PIPELINE" | tee "$MAIN_LOG"
echo "Started: $(date)" | tee -a "$MAIN_LOG"
echo "=" | tee -a "$MAIN_LOG"
echo "" | tee -a "$MAIN_LOG"

# Collections in priority order
COLLECTIONS=("lumi-pro" "lumi-flex" "lumi-arc" "lumi-indoor" "lumi-outdoor" "lumi-deco")

for COLLECTION in "${COLLECTIONS[@]}"; do
    echo "" | tee -a "$MAIN_LOG"
    echo "================================================" | tee -a "$MAIN_LOG"
    echo "Collection: $COLLECTION" | tee -a "$MAIN_LOG"
    echo "Started: $(date)" | tee -a "$MAIN_LOG"
    echo "================================================" | tee -a "$MAIN_LOG"
    echo "" | tee -a "$MAIN_LOG"
    
    # Get product count for this collection
    PRODUCT_COUNT=$(python3 -c "
from pymongo import MongoClient
client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']
count = db.products.count_documents({'collection_slug': '$COLLECTION', 'merged_flat_products': {'\\\$ne': False}})
print(count)
")
    
    echo "  Products to process: $PRODUCT_COUNT" | tee -a "$MAIN_LOG"
    
    # Optimize batch size based on collection size
    if [ "$PRODUCT_COUNT" -gt 3000 ]; then
        BATCH_SIZE=300
    elif [ "$PRODUCT_COUNT" -gt 1000 ]; then
        BATCH_SIZE=200
    else
        BATCH_SIZE=100
    fi
    
    echo "  Batch size: $BATCH_SIZE" | tee -a "$MAIN_LOG"
    echo "" | tee -a "$MAIN_LOG"
    
    # Run enrichment
    python /app/backend/ai_enrich_collection.py \
        --collection "$COLLECTION" \
        --batch-size "$BATCH_SIZE" \
        --parents-only \
        2>&1 | tee -a "$MAIN_LOG"
    
    EXIT_CODE=$?
    
    if [ $EXIT_CODE -eq 0 ]; then
        echo "✅ $COLLECTION completed successfully" | tee -a "$MAIN_LOG"
    else
        echo "❌ $COLLECTION failed (exit code: $EXIT_CODE)" | tee -a "$MAIN_LOG"
        echo "   Continuing to next collection..." | tee -a "$MAIN_LOG"
    fi
    
    # Log progress to separate file for easy monitoring
    python3 << PYEOF | tee -a "$PROGRESS_LOG"
from pymongo import MongoClient
from datetime import datetime
client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

total = db.products.count_documents({'collection_slug': '$COLLECTION', 'merged_flat_products': {'\\\$ne': False}})
cct = db.products.count_documents({
    'collection_slug': '$COLLECTION',
    'merged_flat_products': {'\\\$ne': False},
    'cct_options': {'\\\$type': 'array', '\\\$ne': []}
})

print(f"[{datetime.now().strftime('%H:%M:%S')}] {'"'$COLLECTION'"':15} {cct}/{total} ({cct/total*100:.1f}%)")
PYEOF
    
    echo "" | tee -a "$MAIN_LOG"
    sleep 3
done

echo "" | tee -a "$MAIN_LOG"
echo "=" | tee -a "$MAIN_LOG"
echo "✅ ALL COLLECTIONS ENRICHMENT COMPLETE!" | tee -a "$MAIN_LOG"
echo "Finished: $(date)" | tee -a "$MAIN_LOG"
echo "=" | tee -a "$MAIN_LOG"

# Final summary
python3 << 'PYEOF' | tee -a "$MAIN_LOG"
from pymongo import MongoClient
client = MongoClient('mongodb://localhost:27017')
db = client['lumibright_cms']

print("")
print("="*70)
print("FINAL ENRICHMENT SUMMARY - ALL COLLECTIONS")
print("="*70)
print("")

collections = ["lumi-pro", "lumi-flex", "lumi-arc", "lumi-indoor", "lumi-outdoor", "lumi-deco"]

for col in collections:
    total = db.products.count_documents({'collection_slug': col, 'merged_flat_products': {'$ne': False}})
    cct = db.products.count_documents({
        'collection_slug': col,
        'merged_flat_products': {'$ne': False},
        'cct_options': {'$type': 'array', '$ne': []}
    })
    colors = db.products.count_documents({
        'collection_slug': col,
        'merged_flat_products': {'$ne': False},
        'colors': {'$type': 'array', '$ne': []}
    })
    
    if total > 0:
        print(f"{col.upper()}: {total} products")
        print(f"  CCT:    {cct:>5}/{total} ({cct/total*100:>5.1f}%)")
        print(f"  Colors: {colors:>5}/{total} ({colors/total*100:>5.1f}%)")
        print("")

PYEOF
