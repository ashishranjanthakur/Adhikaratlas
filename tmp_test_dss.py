#!/usr/bin/env python3
"""Live DSS endpoint tests"""
import requests, json

base = 'http://localhost:5001'

def test(label, payload, show=5):
    print(f"\n=== {label} ===")
    r = requests.post(f'{base}/dss', json=payload, timeout=10)
    d = r.json()
    meta = d.get('meta', {})
    print(f"  State: {meta.get('state')}, Crops: {meta.get('crops_used')}")
    print(f"  Sources: {meta.get('data_sources')}")
    for i, rec in enumerate(d['recommendations'][:show]):
        print(f"  {i+1}. {rec}")
    total = len(d['recommendations'])
    if total > show:
        print(f"  ... +{total - show} more ({total} total)")
    return d

# Test 1: Known holder with database match
test("Known holder (Ramesh Kumar Gond)", {
    'name': 'Ramesh Kumar Gond', 'village': 'Bamhani',
    'area': '2.5 acres', 'type': 'IFR'
})

# Test 2: New holder but OCR provided crops/state (should use caller data)
test("New holder + OCR crops override", {
    'name': 'New Farmer', 'village': 'Bamhani',
    'area': '1.5 acres', 'type': 'IFR',
    'crops': ['Cotton', 'Turmeric'], 'state': 'Madhya Pradesh'
})

# Test 3: CFR community
test("CFR large community claim", {
    'name': 'Kutingia Village Committee', 'village': 'Kutingia',
    'area': '315 acres', 'type': 'CFR'
})

# Test 4: Unknown village, purely OCR data
test("Unknown village (OCR only)", {
    'name': 'Test Person', 'village': 'Newville',
    'area': '3 acres', 'type': 'IFR',
    'crops': ['Wheat', 'Jowar'], 'state': 'Telangana',
    'water_source': 'Borewell'
})

# Test 5: PM-KISAN eligibility check
print("\n=== PM-KISAN eligibility (should be YES for <=5 acres) ===")
for area in ['0.5 acres', '2 acres', '5 acres', '6 acres']:
    r = requests.post(f'{base}/dss', json={
        'name': 'Test', 'village': 'Bamhani', 'area': area, 'type': 'IFR'
    }, timeout=5)
    d = r.json()
    has = any('PM-KISAN:' in rec for rec in d['recommendations'])
    print(f"  {area}: eligible = {has}")

# Test 6: Odisha millets mission should fire for finger millet
print("\n=== Odisha Millets Mission trigger ===")
d = test("Laxmi Mallick (Kutingia, Odisha)", {
    'name': 'Laxmi Mallick', 'village': 'Kutingia',
    'area': '1.5 acres', 'type': 'IFR'
})
has_millets = any('Millets Mission' in r for r in d['recommendations'])
print(f"  Has Millets Mission: {has_millets}")

# Test 7: Telangana Rythu Bandhu with correct Rs calculation
d = test("Telangana cotton farmer", {
    'name': 'Laxmi Bai Koya', 'village': 'Indravelli',
    'area': '1.8 acres', 'type': 'IFR'
})
has_rythu = any('Rythu Bandhu' in r for r in d['recommendations'])
print(f"  Has Rythu Bandhu: {has_rythu}")

print("\n=== ALL DSS TESTS COMPLETE ===")
