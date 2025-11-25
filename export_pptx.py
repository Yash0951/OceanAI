from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from io import BytesIO
from typing import List
from models import ContentBlock

def create_powerpoint_presentation(title: str, content_blocks: List[ContentBlock]) -> BytesIO:
    """
    Create a PowerPoint presentation from content blocks.
    """
    prs = Presentation()
    
    # Add title slide
    title_slide_layout = prs.slide_layouts[0]  # Title slide layout
    slide = prs.slides.add_slide(title_slide_layout)
    title_placeholder = slide.shapes.title
    subtitle_placeholder = slide.placeholders[1]
    
    title_placeholder.text = title
    subtitle_placeholder.text = "AI-Generated Presentation"
    
    # Add content slides
    for block in content_blocks:
        # Use bullet point layout for content
        bullet_layout = prs.slide_layouts[1]  # Title and Content layout
        content_slide = prs.slides.add_slide(bullet_layout)
        
        # Set slide title
        title_shape = content_slide.shapes.title
        title_shape.text = block.title
        
        # Add content as bullet points
        content_text = block.refined_text if block.refined_text else block.original_text
        if content_text:
            # Split content into bullet points
            content_placeholder = content_slide.placeholders[1]
            text_frame = content_placeholder.text_frame
            
            # Split by common delimiters and newlines
            bullet_points = []
            for delimiter in ['•', '-', '*', '•']:
                if delimiter in content_text:
                    bullet_points = [point.strip() for point in content_text.split(delimiter) if point.strip()]
                    break
            
            # If no bullets found, split by sentences or newlines
            if not bullet_points:
                bullet_points = [sent.strip() for sent in content_text.split('.') if sent.strip()]
                if len(bullet_points) == 1:
                    bullet_points = [line.strip() for line in content_text.split('\n') if line.strip()]
            
            # Add bullet points
            if bullet_points:
                text_frame.text = bullet_points[0]
                for point in bullet_points[1:8]:  # Limit to 7 additional bullets
                    if point and len(point) > 5:  # Filter out very short points
                        p = text_frame.add_paragraph()
                        p.text = point
                        p.level = 0
            else:
                text_frame.text = content_text[:200]  # Fallback to plain text
    
    # Save to BytesIO object
    buffer = BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    
    return buffer