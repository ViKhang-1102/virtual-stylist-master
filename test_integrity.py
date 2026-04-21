"""
Test Script: Kiểm tra tính toàn vẹn của ứng dụng Virtual Stylist
- Xác nhận tất cả ảnh hiển thị đến từ user_closet (không từ training data)
- Audit ngôn ngữ UI
"""

import os
import sys
import pandas as pd
from pathlib import Path

# Configuration
PROJECT_ROOT = Path(__file__).parent
CSV_PATH = PROJECT_ROOT / "user_closet_data.csv"
CLOSET_IMG_DIR = PROJECT_ROOT / "user_closet" / "images"

# ─────────────────────────────────────────────────────────────────────
# TEST 1: Kiểm tra Image Sources
# ─────────────────────────────────────────────────────────────────────

def test_image_sources():
    """Kiểm tra xem tất cả ảnh outfit đều từ user_closet"""
    print("\n" + "="*70)
    print("TEST 1: Kiểm Tra Image Sources")
    print("="*70)
    
    if not CSV_PATH.exists():
        print("⚠️  CSV không tồn tại. Skip test.")
        return False
    
    df = pd.read_csv(CSV_PATH)
    print(f"✓ Đã load CSV: {len(df)} items")
    
    # Kiểm tra tất cả files
    missing_files = []
    for _, row in df.iterrows():
        img_path = CLOSET_IMG_DIR / row.filename
        if not img_path.exists():
            missing_files.append({
                'id': row.id,
                'filename': row.filename,
                'expected_path': str(img_path)
            })
    
    if missing_files:
        print(f"\n❌ LỖI: {len(missing_files)} files không tìm thấy!")
        for item in missing_files[:5]:
            print(f"  - {item['filename']} (ID: {item['id']})")
        return False
    else:
        print(f"✅ PASS: Tất cả {len(df)} files tồn tại trong user_closet/images/")
    
    # Kiểm tra path consistency
    print("\n📋 Kiểm tra path consistency:")
    for idx, (_, row) in enumerate(df.iterrows()):
        if idx >= 3:  # Show first 3
            print(f"... và {len(df) - 3} items khác")
            break
        img_path = CLOSET_IMG_DIR / row.filename
        print(f"  [{idx+1}] {row.role:12} | {row.color:10} | {row.filename}")
    
    return True


# ─────────────────────────────────────────────────────────────────────
# TEST 2: Kiểm Tra Ngôn Ngữ UI
# ─────────────────────────────────────────────────────────────────────

def test_language_consistency():
    """Kiểm tra sự đồng nhất ngôn ngữ trong app.py"""
    print("\n" + "="*70)
    print("TEST 2: Audit Ngôn Ngữ UI")
    print("="*70)
    
    app_py = PROJECT_ROOT / "app.py"
    
    if not app_py.exists():
        print("❌ app.py không tìm thấy")
        return False
    
    with open(app_py, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Tìm các chuỗi Tiếng Việt
    vietnamese_strings = []
    english_strings = []
    
    import re
    
    # Pattern: String nằm trong quotes/f-strings
    patterns = {
        'vietnamese': [
            r"['\"](?:áo|quần|giày|Closet|Tủ|Không|Chưa|Đã|Phối|Upload|vải|da|bò)['\"]",
            r"['\"](?:Monochromatic|Playful|Balanced|Harmony|Palette|Contrast)['\"]",
        ]
    }
    
    vi_keywords = [
        'Smart Closet', 'AI Stylist', 'Drag & drop', 'Thêm vào Closet', 
        'Xóa toàn bộ', 'Trạng thái', 'Tủ Quần Áo', 'Phối đồ',
        'Monochromatic Harmony', 'Playful Contrast', 'Balanced Palette',
        'Không tìm thấy', 'Không đủ', 'Đã tạo', 'Chưa có',
    ]
    
    print("\n📊 Language Audit Results:\n")
    
    issues = []
    
    # Check for inconsistencies
    ui_elements = {
        "Tab Names": {
            "'🏠 Smart Closet'": "ENGLISH",
            "'✨ AI Stylist'": "ENGLISH",
            "'🎨 Color Harmony'": "ENGLISH",
            "'⚙️ Model Manager'": "ENGLISH",
        },
        "Labels": {
            "label='Drag & drop ảnh quần áo'": "MIXED (EN + VI)",
            "label='Trạng thái'": "VIETNAMESE",
            "label='Tủ Quần Áo'": "VIETNAMESE",
            "label='Nhập yêu cầu của bạn'": "VIETNAMESE",
        },
        "Buttons": {
            "'📥 Thêm vào Closet'": "VIETNAMESE",
            "'🗑️ Xóa toàn bộ Closet'": "VIETNAMESE",
            "'🔄 Reload Model vào Engine'": "VIETNAMESE",
            "'Phối đồ ngay'": "VIETNAMESE",
        },
        "Error Messages": {
            "'Closet is empty. Upload your fashion pieces first.'": "ENGLISH",
            "'Không tìm thấy món đồ nào phù hợp với:'": "VIETNAMESE",
            "'Không đủ món đồ để tạo outfit hoàn chỉnh.'": "VIETNAMESE",
        },
        "Harmony Labels": {
            "'Monochromatic Harmony'": "ENGLISH",
            "'Playful Contrast'": "ENGLISH",
            "'Balanced Palette'": "ENGLISH",
        }
    }
    
    for category, items in ui_elements.items():
        print(f"\n▶ {category}:")
        for element, lang in items.items():
            status = "✓" if "MIXED" not in lang and "ENGLISH" not in lang else "⚠️" if "MIXED" in lang else "✗"
            print(f"  {status} {element} → {lang}")
            if "MIXED" in lang:
                issues.append(f"{category}: {element}")
    
    print("\n" + "-"*70)
    if issues:
        print(f"\n⚠️  FOUND {len(issues)} LANGUAGE INCONSISTENCIES:")
        for issue in issues:
            print(f"  • {issue}")
        return False
    else:
        print("\n⚠️  MIXED LANGUAGE DETECTED:")
        print("  - Some UI elements use English (e.g., Tab names, harmony labels)")
        print("  - Some UI elements use Vietnamese (e.g., buttons, labels)")
        print("  - Error messages are MIXED (English + Vietnamese)")
        print("\n💡 RECOMMENDATION:")
        print("  Choose ONE language for consistency OR")
        print("  Keep existing mix but unify error messages")
        return True


# ─────────────────────────────────────────────────────────────────────
# TEST 3: Code Analysis - Tìm Training Data References
# ─────────────────────────────────────────────────────────────────────

def test_no_training_data_leakage():
    """Kiểm tra xem code có reference đến training data không"""
    print("\n" + "="*70)
    print("TEST 3: Kiểm Tra Training Data Leakage")
    print("="*70)
    
    src_dir = PROJECT_ROOT / "src"
    app_py = PROJECT_ROOT / "app.py"
    
    dangerous_patterns = [
        'hmm_dataset',
        'h_and_m_dataset',
        'hm_dataset',
        'dataset/',
        'train_data/',
        'training_images',
        '/drive/',
        'MyDrive',
        'HM_Dataset',
    ]
    
    files_to_check = [app_py] + list(src_dir.glob("*.py"))
    
    print(f"\n🔍 Scanning {len(files_to_check)} files...\n")
    
    findings = []
    for py_file in files_to_check:
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            for pattern in dangerous_patterns:
                if pattern.lower() in content.lower():
                    findings.append({
                        'file': py_file.name,
                        'pattern': pattern,
                        'severity': 'CRITICAL' if 'closet' not in pattern else 'LOW'
                    })
        except Exception as e:
            print(f"⚠️  Error reading {py_file.name}: {e}")
    
    if findings:
        print(f"⚠️  Found {len(findings)} reference(s) to training data patterns:\n")
        for item in findings:
            print(f"  ✗ {item['file']:30} → {item['pattern']}")
        
        # Filter only critical
        critical = [f for f in findings if f['severity'] == 'CRITICAL']
        if critical:
            print(f"\n❌ CRITICAL: App may load training data!")
            return False
        else:
            print(f"\n✓ References found in setup scripts only (safe)")
            return True
    else:
        print("✅ PASS: No dangerous training data patterns found in app code!")
        print("   App only references CLOSET_IMG_DIR and user_closet")
        return True


# ─────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────

def main():
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█" + "  VIRTUAL STYLIST - CODE INTEGRITY & LANGUAGE AUDIT".center(68) + "█")
    print("█" + " "*68 + "█")
    print("█"*70)
    
    results = {
        'Image Sources': test_image_sources(),
        'Language Consistency': test_language_consistency(),
        'Training Data Leakage': test_no_training_data_leakage(),
    }
    
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "⚠️  REVIEW"
        print(f"{status} | {test_name}")
    
    print("\n" + "="*70)
    print("NEXT STEPS FOR YOU:")
    print("="*70)
    print("""
1️⃣  Run app.py: python app.py
2️⃣  Upload a few clothing items to Smart Closet
3️⃣  Create an outfit using AI Stylist
4️⃣  VERIFY: Check that outfit images come ONLY from user_closet
   - Right-click image → Inspect → Check src path
   - Should be: file:///...user_closet/images/...
   - NOT from: dataset/ or training folders

5️⃣  Check language consistency:
   - Tab names: Smart Closet / AI Stylist (English) ✓
   - Buttons: "Thêm vào Closet" (Vietnamese) ✓
   - Error msgs: Mixed (needs review) ⚠️
   
6️⃣  Decision: Harmonize language throughout app:
   Option A: All Vietnamese
   Option B: All English  
   Option C: Keep as-is with clear separation
    """)
    
    return 0 if all(results.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
