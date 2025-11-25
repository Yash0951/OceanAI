from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from io import BytesIO
from typing import List
from models import ContentBlock

def create_word_document(title: str, content_blocks: List[ContentBlock]) -> BytesIO:
    """
    Create a Word document from content blocks.
    """
    doc = Document()
    
    # Add title page
    title_paragraph = doc.add_heading(title, 0)
    title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add some spacing
    doc.add_paragraph()
    
    # Add table of contents placeholder
    toc_heading = doc.add_heading('Table of Contents', 1)
    toc_paragraph = doc.add_paragraph('Generated content will appear below:')
    
    # Add page break
    doc.add_page_break()
    
    # Add content sections
    for block in content_blocks:
        # Add section header
        heading = doc.add_heading(block.title, 1)
        
        # Add content (use refined text if available, otherwise original)
        content_text = block.refined_text if block.refined_text else block.original_text
        if content_text:
            paragraphs = content_text.split('\n')
            for paragraph_text in paragraphs:
                if paragraph_text.strip():
                    paragraph = doc.add_paragraph(paragraph_text.strip())
                    paragraph.style = 'Normal'
                    
                    # Set font size
                    for run in paragraph.runs:
                        run.font.size = Pt(12)
        
        # Add spacing between sections
        doc.add_paragraph()
    
    # Save to BytesIO object
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    
    return buffer