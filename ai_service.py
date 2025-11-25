import asyncio
from typing import List, Optional
from sqlalchemy.orm import Session
from models import Project, ContentBlock, User
import random

async def mock_gemini_api(prompt: str, context: str = "") -> str:
    """
    Mock Google Gemini API function.
    Replace this with actual Gemini API call when you have the API key.
    """
    await asyncio.sleep(1)  # Simulate API delay
    
    # Mock responses based on prompt type
    if "section" in prompt.lower() or "document" in prompt.lower():
        responses = [
            f"This is a comprehensive section about {prompt}. It covers all the essential aspects and provides detailed insights into the topic. The content is well-structured and informative, suitable for professional documentation.",
            f"In this section, we explore {prompt} in depth. The analysis covers key concepts, practical applications, and important considerations that readers should be aware of.",
            f"The following content addresses {prompt} with a focus on clarity and completeness. This section provides valuable information that enhances the overall document quality."
        ]
    elif "slide" in prompt.lower() or "presentation" in prompt.lower():
        responses = [
            f"This slide covers {prompt}. Key points include: • Main concept overview • Important details • Practical applications • Summary of key takeaways",
            f"Presentation slide about {prompt}. Highlights: • Introduction to topic • Core principles • Real-world examples • Next steps",
            f"Slide content for {prompt}: • Definition and context • Key benefits • Implementation strategies • Conclusion and recommendations"
        ]
    else:
        responses = [
            f"Generated content for: {prompt}. This text provides comprehensive coverage of the topic with relevant details and examples.",
            f"Content about {prompt}: This section includes important information, practical insights, and actionable recommendations.",
            f"Here's the generated text for {prompt}: Well-researched content that addresses the topic thoroughly and professionally."
        ]
    
    return random.choice(responses)

async def generate_content_for_project(db: Session, project_id: int) -> bool:
    """
    Generate content for all sections/slides in a project.
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        return False
    
    content_blocks = db.query(ContentBlock).filter(ContentBlock.project_id == project_id).order_by(ContentBlock.sequence_order).all()
    
    for block in content_blocks:
        if not block.original_text:  # Only generate if no original text exists
            prompt = f"Generate content for {block.title}"
            if project.type == "pptx":
                prompt = f"Generate presentation slide content for: {block.title}"
            elif project.type == "docx":
                prompt = f"Generate document section content for: {block.title}"
            
            generated_text = await mock_gemini_api(prompt)
            block.original_text = generated_text
            db.commit()
    
    return True

async def refine_content(block: ContentBlock, refinement_prompt: str) -> str:
    """
    Refine existing content based on user prompt.
    """
    original_text = block.refined_text or block.original_text
    
    refinement_instructions = {
        "shorter": "Make this text more concise and brief while keeping the key points.",
        "longer": "Expand this text with more details, examples, and comprehensive coverage.",
        "formal": "Rewrite this text in a more formal, professional tone suitable for business documentation.",
        "casual": "Rewrite this text in a more casual, conversational tone.",
        "simple": "Simplify this text to make it easier to understand for a general audience.",
        "technical": "Make this text more technical and detailed for a specialized audience."
    }
    
    # Map common refinement requests
    instruction = refinement_instructions.get(refinement_prompt.lower(), refinement_prompt)
    
    prompt = f"""Refine the following text based on this instruction: {instruction}

Original text:
{original_text}

Provide the refined version:"""
    
    refined_text = await mock_gemini_api(prompt, original_text)
    return refined_text