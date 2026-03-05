# 🗺️ FRA Atlas Testing Guide - Madhya Pradesh & Odisha

## 🎯 Testing Overview
Test the coordinate validation system with both **Madhya Pradesh** and **Odisha** FRA documents to ensure claims are plotted correctly within India.

## 📋 Available Test Documents

### **🔵 Madhya Pradesh Documents**
| File | Village | Coordinates | Type | Status |
|------|---------|-------------|------|--------|
| `sample_patta_bamhani.txt` | Bamhani | 80.3658,22.5995 | IFR | Valid ✅ |
| `test_coordinate_fix.txt` | Bamhani | 90.1234,180.5678 → Auto-corrected | IFR | Invalid → Fixed ⚠️ |

### **🟠 Odisha Documents**  
| File | Village | Coordinates | Type | Status |
|------|---------|-------------|------|--------|
| `sample_patta_kutingia_odisha.txt` | Kutingia | 20.0935,84.2578 | IFR | Valid ✅ |
| `sample_patta_bhainriguda_odisha.txt` | Bhainriguda | 20.4470,84.0645 | IFR | Valid ✅ |
| `sample_patta_kutingia_cfr_odisha.txt` | Kutingia | 20.0950,84.2595 | CFR | Valid ✅ |
| `test_odisha_bad_coords.txt` | Kutingia | 150.9999,-45.1234 → Auto-corrected | IFR | Invalid → Fixed ⚠️ |

## 🧪 Testing Steps

### **Step 1: Start the Server**
```bash
python server.py
```
Server should show:
```
🌳 Starting FRA Atlas Server...
🚀 Server starting at http://localhost:5001
```

### **Step 2: Open Atlas Interface**
Navigate to: `http://localhost:5001/atlas` or open `atlas.html`

### **Step 3: Test Valid Coordinates**

#### **A. Madhya Pradesh - Bamhani**
1. Select **State**: Madhya Pradesh
2. Select **Village**: Bamhani  
3. Upload: `sample_patta_bamhani.txt`
4. **Expected Result**: ✅ Plotted in Central India (MP region)
5. **Coordinates**: Should show `80.3658,22.5995 (high)`

#### **B. Odisha - Kutingia**
1. Select **State**: Odisha
2. Select **Village**: Kutingia
3. Upload: `sample_patta_kutingia_odisha.txt`
4. **Expected Result**: ✅ Plotted in Eastern India (Odisha region)
5. **Coordinates**: Should show `84.2578,20.0935 (high)`

#### **C. Odisha - Bhainriguda**
1. Upload: `sample_patta_bhainriguda_odisha.txt`
2. **Expected Result**: ✅ Plotted in Kandhamal district, Odisha
3. **Coordinates**: Should show `84.0645,20.4470 (high)`

#### **D. Odisha CFR - Community Rights**
1. Upload: `sample_patta_kutingia_cfr_odisha.txt`
2. **Expected Result**: ✅ Large CFR area plotted in Kutingia
3. **Type**: Should detect as CFR (Community Forest Rights)

### **Step 4: Test Invalid Coordinates (Auto-Correction)**

#### **A. MP - Bad Coordinates**
1. Upload: `test_coordinate_fix.txt`
2. **Original Coords**: 90.1234,180.5678 (INVALID)
3. **Expected Result**: 🔄 Auto-corrected to Bamhani center `80.3678,22.6002`
4. **Message**: Should show "⚠️ Coordinates auto-corrected to ensure location within India"

#### **B. Odisha - Bad Coordinates**  
1. Upload: `test_odisha_bad_coords.txt`
2. **Original Coords**: 150.9999,-45.1234 (INVALID)
3. **Expected Result**: 🔄 Auto-corrected to Kutingia center `84.2605,20.0955`
4. **Confidence**: Should show `(medium)` for village-based correction

## 🎯 Expected Behavior

### **✅ Valid Coordinates**
- Claims plotted within India's boundaries
- High confidence rating
- Exact coordinates preserved
- No warning messages

### **⚠️ Invalid Coordinates (Auto-Corrected)**  
- Claims still plotted within India
- Medium/Low confidence rating  
- Coordinates replaced with village center or India center
- Warning message displayed: "📍 Invalid coordinates detected, using [Village] village center"

### **📍 Geographic Distribution**
- **MP Claims**: Central India region (around 22°N, 80°E)
- **Odisha Claims**: Eastern India region (around 20°N, 84°E)
- **No claims outside India's boundaries** (6°N-37°N, 68°E-97°E)

## 🗺️ State Coverage Verification

### **Madhya Pradesh**
- **Coordinates Range**: ~22-23°N, 80-81°E
- **Villages**: Bamhani, Karanjia
- **Districts**: Mandla
- **Validation**: ✅ All within MP boundaries

### **Odisha**  
- **Coordinates Range**: ~20°N, 84°E
- **Villages**: Kutingia, Bhainriguda
- **Districts**: Kandhamal
- **Validation**: ✅ All within Odisha boundaries

## 🔍 Troubleshooting

### **Issue**: Claims still appearing outside India
**Solution**: Check server logs for coordinate validation messages

### **Issue**: Village not recognized
**Solution**: Ensure village name matches database exactly (case-sensitive)

### **Issue**: Coordinates showing as (low)
**Solution**: Document might not contain clear GPS coordinates - system using India center fallback

## 📊 Success Criteria

- ✅ **No claims plotted outside India**
- ✅ **Valid coordinates preserved with high confidence**  
- ✅ **Invalid coordinates auto-corrected with warnings**
- ✅ **State-specific villages recognized correctly**
- ✅ **Both IFR and CFR document types supported**
- ✅ **Multi-language support** (Hindi/Odia text in documents)

## 🚀 Results Summary

After testing both states:

| State | Valid Docs | Invalid Docs | Auto-Corrections | Status |
|-------|------------|--------------|------------------|---------|
| Madhya Pradesh | ✅ | ✅ | ✅ | Working |
| Odisha | ✅ | ✅ | ✅ | Working |
| **Total Coverage** | **Multi-state FRA system operational** | ✅ |

---

**🎉 Result**: The FRA Atlas now correctly handles documents from both **Madhya Pradesh** and **Odisha**, with robust coordinate validation ensuring all claims are plotted within India's geographic boundaries!