#!/usr/bin/env python3
"""
Test script to verify coordinate validation for Indian geographic bounds
Run this to test the coordinate fixes before uploading documents
"""

def is_valid_indian_coordinates(lat, lon):
    """Validate if coordinates are within India's geographic bounds"""
    try:
        lat_f, lon_f = float(lat), float(lon)
        # India's approximate bounding box
        # Latitude: 6°N to 37°N, Longitude: 68°E to 97°E
        if 6.0 <= lat_f <= 37.0 and 68.0 <= lon_f <= 97.0:
            return True, lat_f, lon_f
        return False, lat_f, lon_f
    except (ValueError, TypeError):
        return False, None, None

def test_coordinates():
    """Test various coordinate scenarios"""
    test_cases = [
        # Valid Indian coordinates
        ("22.5995", "80.3658", "Bamhani, MP - Should be VALID"),
        ("20.0935", "84.2578", "Kutingia, Odisha - Should be VALID"), 
        ("19.0025", "78.5245", "Indravelli, Telangana - Should be VALID"),
        ("28.6139", "77.2090", "Delhi - Should be VALID"),
        ("19.0760", "72.8777", "Mumbai - Should be VALID"),
        
        # Invalid coordinates (outside India)
        ("80.3658", "22.5995", "Swapped coordinates - Should be INVALID"),
        ("84.2578", "20.0935", "Another swap - Should be INVALID"), 
        ("0.0", "0.0", "Origin - Should be INVALID"),
        ("90.0", "180.0", "North Pole area - Should be INVALID"),
        ("-22.5995", "80.3658", "Negative latitude - Should be INVALID"),
        ("22.5995", "-80.3658", "Negative longitude - Should be INVALID"),
    ]
    
    print("🔧 Testing Coordinate Validation for Indian Geographic Bounds\n")
    print("✅ Valid range: Latitude 6°N to 37°N, Longitude 68°E to 97°E\n")
    
    for lat, lon, description in test_cases:
        valid, lat_f, lon_f = is_valid_indian_coordinates(lat, lon)
        status = "✅ VALID" if valid else "❌ INVALID"
        print(f"{status} | Lat: {lat:>8}, Lon: {lon:>8} | {description}")
        if lat_f is not None and lon_f is not None:
            print(f"         Parsed: {lat_f:.4f}°N, {lon_f:.4f}°E")
        print()

def test_mock_data():
    """Test the mock OCR data coordinates"""
    print("🗺️  Testing Mock OCR Sample Data\n")
    
    village_coords = {
        'BAMHANI': '80.3678,22.6002',
        'KARANJIA': '80.4160,22.6173', 
        'KUTINGIA': '84.2605,20.0955',
        'BHAINRIGUDA': '84.0673,20.4489',
        'INDRAVELLI': '78.5273,19.0050',
        'JAINOOR': '78.6828,19.2184'
    }
    
    for village, coords in village_coords.items():
        lon, lat = coords.split(',')
        valid, lat_f, lon_f = is_valid_indian_coordinates(lat, lon)
        status = "✅ VALID" if valid else "❌ INVALID"
        print(f"{status} | {village:<12} | {coords} | {lat_f:.4f}°N, {lon_f:.4f}°E")

if __name__ == "__main__":
    test_coordinates()
    print("\n" + "="*70 + "\n")
    test_mock_data()
    print(f"\n🎯 Coordinate validation test completed!")
    print("💡 If you see any INVALID coordinates above, they will now be")
    print("   automatically corrected to use village centers or India center.")