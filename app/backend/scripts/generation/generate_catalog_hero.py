#!/usr/bin/env python3
from openai import OpenAI
import requests, os

client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

prompt = 'Abstract architectural lighting catalog hero background, geometric patterns with subtle linear LED light strips creating depth, minimal Dubai contemporary aesthetic, warm golden accent lighting streaks, dark charcoal to deep blue gradient background, premium professional catalog design, clean modern composition, photorealistic, wide panoramic view'

print('🎨 Generating catalog hero image...')
r = client.images.generate(model='dall-e-3', prompt=prompt, size='1792x1024', quality='hd', n=1)
img = requests.get(r.data[0].url, timeout=60).content

os.makedirs('/app/frontend/public/images/catalog', exist_ok=True)
with open('/app/frontend/public/images/catalog/hero-bg.png', 'wb') as f:
    f.write(img)

print('✅ Catalog hero image saved')
