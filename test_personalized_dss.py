#!/usr/bin/env python3
"""
Test script to demonstrate the new personalized DSS recommendations
based on real FRA data characteristics
"""

import requests
import json

def test_dss_recommendations():
    """Test different FRA claims to show personalized recommendations"""
    
    server_url = "http://localhost:5001"
    
    # Test cases with different characteristics
    test_cases = [
        {
            "name": "Test Case 1: Ramesh Kumar Gond (MP - Paddy Farmer)",
            "payload": {
                "name": "Ramesh Kumar Gond",
                "village": "Bamhani",
                "area": "2.5 acres",
                "type": "IFR",
                "water_index": 0.28,
                "tribal": True
            }
        },
        {
            "name": "Test Case 2: Laxmi Mallick (Odisha - Millets Farmer)",
            "payload": {
                "name": "Laxmi Mallick",
                "village": "Kutingia",
                "area": "1.5 acres",
                "type": "IFR", 
                "water_index": 0.25,
                "tribal": True
            }
        },
        {
            "name": "Test Case 3: Kutingia Community (Odisha CFR)",
            "payload": {
                "name": "Kutingia Village Committee",
                "village": "Kutingia",
                "area": "315.7 acres", 
                "type": "CFR",
                "water_index": 0.25,
                "tribal": True
            }
        },
        {
            "name": "Test Case 4: Laxmi Bai Koya (Telangana - Cotton Farmer)",
            "payload": {
                "name": "Laxmi Bai Koya",
                "village": "Indravelli",
                "area": "1.8 acres",
                "type": "IFR",
                "water_index": 0.28,
                "tribal": True
            }
        },
        {
            "name": "Test Case 5: Small Farmer (Generic)", 
            "payload": {
                "name": "Small Farmer",
                "village": "Unknown",
                "area": "0.5 acres",
                "type": "IFR",
                "water_index": 0.4,
                "tribal": True
            }
        }
    ]
    
    print("🔍 Testing Personalized DSS Recommendations")
    print("=" * 60)
    print()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"🧪 {test_case['name']}")
        print("-" * 50)
        
        try:
            response = requests.post(
                f"{server_url}/dss",
                headers={'Content-Type': 'application/json'},
                json=test_case['payload'],
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                recommendations = data.get('recommendations', [])
                
                print(f"📍 Location: {test_case['payload']['village']}")
                print(f"🌾 Area: {test_case['payload']['area']}")  
                print(f"🏷️ Type: {test_case['payload']['type']}")
                print(f"💧 Water Index: {test_case['payload']['water_index']}")
                print()
                print(f"📊 Generated {len(recommendations)} personalized recommendations:")
                
                for j, rec in enumerate(recommendations, 1):
                    # Color-code priority recommendations
                    if rec.startswith('🔥'):
                        print(f"  {j:2d}. {rec} ⭐ PRIORITY")
                    else:
                        print(f"  {j:2d}. {rec}")
                        
                print()
                
            else:
                print(f"❌ Error: HTTP {response.status_code}")
                print(f"   {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Error: Cannot connect to server. Make sure server is running on localhost:5001")
            break
        except requests.exceptions.Timeout:
            print("❌ Error: Request timeout")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            
        print("=" * 60)
        print()

def compare_old_vs_new():
    """Show the difference between old generic vs new personalized recommendations"""
    
    print("🔄 OLD vs NEW DSS Comparison")
    print("=" * 50)
    print()
    
    print("❌ OLD SYSTEM (Generic):")
    print("   - Same recommendations for everyone")
    print("   - PM-KISAN, Jal Jeevan Mission, MGNREGA")
    print("   - No consideration of crops, location, or land characteristics")
    print()
    
    print("✅ NEW SYSTEM (Personalized):")
    print("   - Different recommendations based on:")
    print("     🌾 Actual crops grown (Paddy, Cotton, Millets, etc.)")
    print("     📍 State-specific schemes (MP, Odisha, Telangana)")
    print("     💧 Water availability & source")
    print("     🌳 Forest cover percentage") 
    print("     🏘️ Village demographics & tribal population")
    print("     📐 Area size & claim type (IFR vs CFR)")
    print("     📅 Years of cultivation")
    print("     💰 Financial eligibility criteria")
    print()

if __name__ == "__main__":
    compare_old_vs_new()
    test_dss_recommendations()
    
    print("🎯 SUMMARY:")
    print("Now each FRA claim gets personalized scheme recommendations")
    print("based on their actual land characteristics, crops, location,")
    print("water availability, and state-specific programs!")
    print()
    print("💡 Try uploading different documents to see unique recommendations!")