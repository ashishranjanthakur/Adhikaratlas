#!/usr/bin/env python3
"""Audit test for extract_fields and DSS logic"""
import sys, os
sys.path.insert(0, '.')
os.environ['PYTHONIOENCODING'] = 'utf-8'

from server import extract_fields, is_valid_indian_coordinates, get_village_coords, REAL_PARCELS, REAL_VILLAGE_DATA

def p(label, result):
    print(f"\n=== {label} ===")
    for k, v in result.items():
        print(f"  {k}: {v}")

# Test 1: Bamhani sample (real file)
with open('sample_patta_bamhani.txt', 'r', encoding='utf-8') as f:
    text1 = f.read()
r1 = extract_fields(text1)
p("BAMHANI FILE", r1)

# Test 2: Kutingia sample (bilingual file)
with open('sample_patta_kutingia.txt', 'r', encoding='utf-8') as f:
    text2 = f.read()
r2 = extract_fields(text2)
p("KUTINGIA FILE", r2)

# Test 3: Minimal text - should gracefully fallback
r3 = extract_fields("Some random text with no FRA fields at all")
p("EMPTY DOC", r3)

# Test 4: Area with hectare unit
r4 = extract_fields("Total extent is 3.75 hectares of land in village Bamhani")
p("AREA HECTARE", r4)

# Test 5: Hindi pattern
r5 = extract_fields("श्री MOHAN SINGH\nग्राम: JAINOOR\nक्षेत्रफल: 2.0 एकड़")
p("HINDI FIELDS", r5)

# Test 6: GPS coords in lon,lat order (common in Indian docs)
r6 = extract_fields("GPS Coordinates: 80.3658, 22.5995")
p("COORDS LON,LAT", r6)

# Test 7: Explicit lat/lon labels
r7 = extract_fields("Latitude: 22.5995 Longitude: 80.3658")
p("COORDS LABELED", r7)

# Test 8: CFR detection
r8 = extract_fields("Community Forest Rights CFR\nVillage: Kutingia\nArea: 315 acres")
p("CFR DETECT", r8)

# Test 9: Survey number shouldn't confuse area extraction
r9 = extract_fields("Survey No: 456/P1\nArea: 1.5 acres\nName: Test Holder\nVillage: Bamhani")
p("SURVEY VS AREA", r9)

# Test 10: No coordinates but known village - fallback
r10 = extract_fields("Name: Someone\nVillage: Bamhani\nArea: 2 acres")
p("VILLAGE FALLBACK", r10)

# Test 11: Name extraction edge case - should not grab header text
r11 = extract_fields("FOREST RIGHTS RECOGNITION CERTIFICATE\nName: Sita Devi\nVillage: Indravelli")
p("NAME VS HEADER", r11)

# Test 12: Multiple numbers - area should pick the right one
r12 = extract_fields("Certificate No: 12345\nSurvey: Kh.134/2\nArea: 2.5 acres\nPopulation: 1247")
p("AREA AMONG NUMBERS", r12)

# Test 13: Acre vs Hectare detection
r13a = extract_fields("Area: 3.5 acres")
r13b = extract_fields("Area: 1.2 hectares")
r13c = extract_fields("Area: 0.8 HA")
print(f"\n=== UNIT DETECTION ===")
print(f"  '3.5 acres' -> {r13a['area']}")
print(f"  '1.2 hectares' -> {r13b['area']}")
print(f"  '0.8 HA' -> {r13c['area']}")

# Test 14: Known village pattern (hardcoded match)
r14 = extract_fields("This document mentions KUTINGIA somewhere in the text")
p("KNOWN VILLAGE MATCH", r14)

# Test 15: Check DSS data linkage - do all villages in REAL_PARCELS have REAL_VILLAGE_DATA?
print("\n=== DSS DATA LINKAGE ===")
parcel_villages = set(p_item['village'] for p_item in REAL_PARCELS)
data_villages = set(REAL_VILLAGE_DATA.keys())
print(f"  Parcel villages: {sorted(parcel_villages)}")
print(f"  Data villages: {sorted(data_villages)}")
missing = parcel_villages - data_villages
if missing:
    print(f"  BUG: Villages in parcels but NOT in village data: {missing}")
else:
    print(f"  OK: All parcel villages have matching village data")

extra = data_villages - parcel_villages
if extra:
    print(f"  NOTE: Villages in data but no parcels: {extra}")

# Test 16: Coordinate validation edge cases
print("\n=== COORDINATE VALIDATION ===")
tests = [
    (22.5995, 80.3658, "Bamhani (valid)"),
    (80.3658, 22.5995, "Swapped (invalid as lat,lon)"),
    (0, 0, "Origin (invalid)"),
    (20.0935, 84.2578, "Kutingia (valid)"),
    (28.6, 77.2, "Delhi (valid)"),
    (8.5, 76.9, "Kerala tip (valid)"),
    (35.0, 75.0, "Kashmir (valid)"),
    (38.0, 75.0, "Beyond India north (invalid)"),
]
for lat, lon, desc in tests:
    valid, _, _ = is_valid_indian_coordinates(lat, lon)
    status = "PASS" if valid else "FAIL"
    print(f"  {status}: ({lat}, {lon}) - {desc}")

print("\n=== AUDIT COMPLETE ===")
