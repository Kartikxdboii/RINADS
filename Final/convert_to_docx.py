"""
Convert RINADS Markdown Report to DOCX
"""
import os

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.style import WD_STYLE_TYPE
except ImportError:
    print("ERROR: python-docx not installed")
    print("Install with: pip install python-docx")
    exit(1)

def create_docx_report():
    """Create DOCX report from markdown files"""
    
    # Create document
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    
    # Files to process in order
    files = [
        '00_Title_and_Contents.md',
        '01_Chapter1_Introduction.md',
        '02_Chapter2_Literature_Review.md',
        '03_Chapter3_System_Design.md',
        '04_Chapter4_Dataset_Preprocessing.md',
        '05_Chapters5-9_Models_Results_Conclusion.md',
        '06_References_and_Appendices.md'
    ]
    
    print("Converting markdown files to DOCX...")
    
    for filename in files:
        print(f"  Processing: {filename}")
        
        if not os.path.exists(filename):
            print(f"    WARNING: File not found, skipping")
            continue
            
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Process content line by line
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
            
            # Heading 1
            if line.startswith('# ') and not line.startswith('## '):
                text = line[2:].strip()
                heading = doc.add_heading(text, level=1)
                heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
            
            # Heading 2
            elif line.startswith('## ') and not line.startswith('### '):
                text = line[3:].strip()
                doc.add_heading(text, level=2)
            
            # Heading 3
            elif line.startswith('### ') and not line.startswith('#### '):
                text = line[4:].strip()
                doc.add_heading(text, level=3)
            
            # Heading 4
            elif line.startswith('#### '):
                text = line[5:].strip()
                doc.add_heading(text, level=4)
            
            # Code block markers
            elif line.startswith('```'):
                continue
            
            # Horizontal rule
            elif line.startswith('---'):
                doc.add_paragraph('_' * 80)
            
            # Table rows (simple detection)
            elif '|' in line and not line.startswith('|---'):
                # Skip table processing for now (complex)
                doc.add_paragraph(line)
            
            # Bold text
            elif line.startswith('**') and line.endswith('**'):
                p = doc.add_paragraph()
                run = p.add_run(line.strip('*'))
                run.bold = True
            
            # List items
            elif line.startswith('- ') or line.startswith('* '):
                text = line[2:].strip()
                doc.add_paragraph(text, style='List Bullet')
            
            # Numbered lists
            elif len(line) > 2 and line[0].isdigit() and line[1:3] in ['. ', ') ']:
                text = line[3:].strip()
                doc.add_paragraph(text, style='List Number')
            
            # Regular paragraph
            else:
                if line and not line.startswith('[') and not line.startswith('!'):
                    doc.add_paragraph(line)
        
        # Add page break after each file (except last)
        if filename != files[-1]:
            doc.add_page_break()
    
    # Save document
    output_file = 'RINADS_Final_Report.docx'
    doc.save(output_file)
    print(f"\n✅ SUCCESS! Created: {output_file}")
    print(f"   File size: {os.path.getsize(output_file) / 1024:.1f} KB")
    print(f"\nYou can now open and edit the file in Microsoft Word.")

if __name__ == '__main__':
    create_docx_report()
