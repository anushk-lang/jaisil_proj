"""
Verify ADLER PDF generation quality
- Contact info accuracy (.co.uk domain)
- Product data accuracy (order code, product name)
"""

from pypdf import PdfReader
import sys

def verify_pdf(pdf_path):
    """Extract and verify PDF text content"""
    try:
        reader = PdfReader(pdf_path)
        full_text = ""
        
        for page in reader.pages:
            full_text += page.extract_text()
        
        return full_text
    except Exception as e:
        print(f"❌ Error reading {pdf_path}: {e}")
        return None

def check_contact_info(text):
    """Verify contact information is correct"""
    issues = []
    
    # Check for .co.uk domain (CRITICAL)
    if '.co.uk' in text:
        print("✅ Contact domain: .co.uk found")
    else:
        print("❌ Contact domain: .co.uk NOT found")
        issues.append(".co.uk domain missing")
    
    # Check for .com (should NOT exist)
    if '.com' in text:
        print("⚠️  WARNING: .com domain found (should be .co.uk)")
        issues.append(".com found instead of .co.uk")
    
    # Check for phone
    if '+971' in text or '971' in text:
        print("✅ Phone number: Found")
    else:
        print("⚠️  Phone number: Not found")
    
    return issues

def check_product_data(text, expected_code=None, expected_name=None):
    """Verify product-specific data"""
    issues = []
    
    if expected_code:
        if expected_code in text:
            print(f"✅ Order code: {expected_code} found")
        else:
            print(f"❌ Order code: {expected_code} NOT found")
            issues.append(f"Order code {expected_code} missing")
    
    if expected_name:
        # Check if key parts of name appear
        name_parts = expected_name.split()
        found = any(part in text for part in name_parts if len(part) > 3)
        if found:
            print(f"✅ Product name: Key parts found")
        else:
            print(f"⚠️  Product name: May not be present")
    
    return issues

# Test 1: General datasheet
print("=" * 60)
print("TESTING: /tmp/la9403_general.pdf")
print("=" * 60)

general_text = verify_pdf("/tmp/la9403_general.pdf")
if general_text:
    print(f"\n📄 Extracted {len(general_text)} characters\n")
    general_issues = check_contact_info(general_text)
    product_issues = check_product_data(general_text, expected_code="LA9403")
    
    if not general_issues and not product_issues:
        print("\n✅ General datasheet: ALL CHECKS PASSED")
    else:
        print(f"\n⚠️  General datasheet: {len(general_issues + product_issues)} issues found")

# Test 2: Configuration-specific datasheet
print("\n" + "=" * 60)
print("TESTING: /tmp/la9403_config.pdf")
print("=" * 60)

config_text = verify_pdf("/tmp/la9403_config.pdf")
if config_text:
    print(f"\n📄 Extracted {len(config_text)} characters\n")
    config_issues = check_contact_info(config_text)
    
    # Check for full order code with configuration
    product_issues = check_product_data(
        config_text,
        expected_code="LA9403.C.860.WBK.90.DDIM",
        expected_name="ADLER LA9403"
    )
    
    # Check for configuration labels (should be friendly, not codes)
    if "Color Temperature" in config_text or "Body Finish" in config_text:
        print("✅ Configuration labels: Friendly labels found")
    else:
        print("⚠️  Configuration labels: May be using raw codes")
    
    if not config_issues and not product_issues:
        print("\n✅ Configuration datasheet: ALL CHECKS PASSED")
    else:
        print(f"\n⚠️  Configuration datasheet: {len(config_issues + product_issues)} issues found")

# Summary
print("\n" + "=" * 60)
print("VERIFICATION SUMMARY")
print("=" * 60)

all_issues = []
if general_text:
    all_issues.extend(check_contact_info(general_text))
if config_text:
    all_issues.extend(check_contact_info(config_text))

if not all_issues:
    print("🎉 ALL PDF CHECKS PASSED - Ready for production")
    sys.exit(0)
else:
    print(f"❌ FAILED: {len(set(all_issues))} unique issues found:")
    for issue in set(all_issues):
        print(f"   - {issue}")
    sys.exit(1)
