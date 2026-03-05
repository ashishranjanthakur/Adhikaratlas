#!/usr/bin/env python3
"""
Quick test to verify DSS gives different recommendations for different villages
"""

import requests
import json

def test_different_villages():
    """Test that different villages get different recommendations"""
    
    server_url = "http://localhost:5001"
    
    test_cases = [
        {
            "name": "Bamhani (MP - Paddy)",
            "data": {"name": "Ramesh Kumar Gond", "village": "Bamhani", "area": "2.5 acres", "type": "IFR", "tribal": True}
        },
        {
            "name": "Kutingia (Odisha - Millets)",
            "data": {"name": "Laxmi Mallick", "village": "Kutingia", "area": "1.5 acres", "type": "IFR", "tribal": True}
        },
        {
            "name": "Indravelli (Telangana - Cotton)",
            "data": {"name": "Laxmi Bai Koya", "village": "Indravelli", "area": "1.8 acres", "type": "IFR", "tribal": True}
        }
    ]
    
    print("🧪 Quick DSS Test - Different Villages Should Get Different Recommendations")
    print("=" * 80)
    
    for test_case in test_cases:
        print(f"\n📍 {test_case['name']}:")
        print("-" * 40)
        
        try:
            response = requests.post(
                f"{server_url}/dss",
                headers={'Content-Type': 'application/json'},
                json=test_case['data'],
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                recommendations = result.get('recommendations', [])
                
                print(f"✅ Got {len(recommendations)} recommendations:")
                for i, rec in enumerate(recommendations[:5], 1):  # Show first 5
                    print(f"  {i}. {rec}")
                if len(recommendations) > 5:
                    print(f"  ... and {len(recommendations)-5} more")
            else:
                print(f"❌ HTTP {response.status_code}: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Server not running. Start server with: python server.py")
            return
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n🎯 Each village should have different recommendations based on:")
    print("   🌾 Different crops (Paddy vs Millets vs Cotton)")
    print("   📍 Different states (MP vs Odisha vs Telangana)")
    print("   💧 Different water conditions")
    print("   🌳 Different forest cover")
    print("   💰 Different state schemes")

if __name__ == "__main__":
    test_different_villages()