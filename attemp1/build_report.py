"""
RINADS Final Project Report — DOCX Generator
=============================================
Runs all build_XX modules to create the final formatted DOCX.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from docx_utils import create_doc

# Import all builders
import build_01_title
import build_02_abstract
import build_03_ch1
import build_04_ch2
import build_05_ch3
import build_06_ch4
import build_07_ch5_refs_appendix

OUTPUT = os.path.join(os.path.dirname(__file__), "RINADS_Final_Project_Report.docx")

def main():
    print("=" * 60)
    print("  RINADS — Final Project Report DOCX Generator")
    print("=" * 60)

    doc = create_doc()

    builders = [
        ("Title + Certificate + Acknowledgement", build_01_title),
        ("Abstract + Abbreviations + TOC", build_02_abstract),
        ("Chapter 1 — Introduction", build_03_ch1),
        ("Chapter 2 — Literature Review", build_04_ch2),
        ("Chapter 3 — Design Flow", build_05_ch3),
        ("Chapter 4 — Results Analysis", build_06_ch4),
        ("Chapter 5 + References + Appendices", build_07_ch5_refs_appendix),
    ]

    for i, (name, module) in enumerate(builders, 1):
        print(f"  [{i}/{len(builders)}] Building: {name}...")
        module.build(doc)

    print(f"\n  Saving to: {OUTPUT}")
    doc.save(OUTPUT)

    # Count approximate pages
    para_count = len(doc.paragraphs)
    table_count = len(doc.tables)
    # Rough estimate: ~3 paragraphs per page + tables/images add pages
    est_pages = max(60, para_count // 3 + table_count * 2)
    print(f"  Paragraphs: {para_count}")
    print(f"  Tables: {table_count}")
    print(f"  Estimated pages: ~{est_pages}+")
    print(f"\n  [OK] Report generated successfully!")
    print(f"  File: {OUTPUT}")
    print("=" * 60)

if __name__ == "__main__":
    main()
