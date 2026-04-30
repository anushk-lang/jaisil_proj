# Outdoor Collection Sorting Fix

## Issue
Ceiling-mounted spot lights with IP65 ratings were appearing at the top of the lumi-outdoor collection, even though they are indoor-style fixtures with outdoor IP protection. Users expect to see true outdoor fixtures (bollards, wall lights, floods) first.

## Root Cause
The sorting logic was only considering:
1. Collection priority
2. Image quality
3. Product name/date

It did not differentiate between **true outdoor fixtures** (bollards, wall-mounted, floods) and **indoor-style fixtures with outdoor IP ratings** (ceiling-recessed spot lights).

## Solution
Added `outdoor_type_priority` scoring to the aggregation pipeline that ranks products within the lumi-outdoor collection:

### Priority Levels (for lumi-outdoor only):
- **Priority 3 (HIGH)**: True outdoor fixtures
  - wall-mounted, bollard, spike-mounted, pole-mounted, floor-recessed, floor-surface, bracket-mounted, inground, underwater
  - These are fixtures designed for outdoor installation
  
- **Priority 1 (LOW)**: Indoor-style fixtures with outdoor IP
  - ceiling-recessed, track, suspended, pendant, recessed
  - These are indoor fixtures with weatherproof ratings

- **Priority 2 (MEDIUM)**: Other/unknown mounting types

### Sort Order (Updated)
1. Collection priority (lumi-indoor/outdoor first)
2. **Outdoor type priority** (NEW - true outdoor fixtures first within outdoor collection)
3. Image quality (best images first)
4. User's sort choice (name/newest/relevance)

## Results

### Before Fix:
Page 1: Mixed with ceiling-recessed spot lights appearing early

### After Fix:
- **Page 1-18**: Bollards, wall lights, floods, inground, underwater, garden lights (TRUE outdoor)
- **Page 19+**: Ceiling-recessed spot lights (indoor-style with outdoor IP)

## Files Modified
- `/app/backend/server.py`: Added outdoor_type_priority field and updated sort order

## Impact
- ✅ Improved UX: Users browsing outdoor collection see relevant outdoor fixtures first
- ✅ No data moved: Products stay in correct collections based on IP rating
- ✅ Better product discovery: True outdoor products are now prominently featured
- ✅ Preserves data integrity: Ceiling products with IP65 stay in outdoor (they ARE outdoor-rated)
