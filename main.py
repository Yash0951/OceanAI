from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import os

from models import User, Project, ContentBlock, get_db, create_tables
from auth import authenticate_user, create_access_token, get_current_active_user, get_password_hash, ACCESS_TOKEN_EXPIRE_MINUTES
from ai_service import generate_content_for_project, refine_content
from export_docx import create_word_document
from export_pptx import create_powerpoint_presentation
from datetime import timedelta

# Create database tables
create_tables()

app = FastAPI(title="AI Document Authoring Platform", version="1.0.0")

# Mount static files
if not os.path.exists("static"):
    os.makedirs("static")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Pydantic models
class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str
    password: str

class ProjectCreate(BaseModel):
    title: str
    type: str  # "docx" or "pptx"
    headers: Optional[List[str]] = None  # For docx projects
    slide_titles: Optional[List[str]] = None  # For pptx projects
    num_slides: Optional[int] = None  # Alternative for pptx projects

class RefineRequest(BaseModel):
    prompt: str

class Token(BaseModel):
    access_token: str
    token_type: str

# Authentication endpoints
@app.post("/register", response_model=Token)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(username=user.username, password_hash=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/login", response_model=Token)
async def login(user: UserLogin, db: Session = Depends(get_db)):
    user_auth = authenticate_user(db, user.username, user.password)
    if not user_auth:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# Project endpoints
@app.get("/projects")
async def get_projects(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    projects = db.query(Project).filter(Project.user_id == current_user.id).all()
    return [{"id": p.id, "title": p.title, "type": p.type, "created_at": p.created_at} for p in projects]

@app.post("/projects")
async def create_project(project: ProjectCreate, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    # Validate project type
    if project.type not in ["docx", "pptx"]:
        raise HTTPException(status_code=400, detail="Project type must be 'docx' or 'pptx'")
    
    # Create project
    db_project = Project(
        user_id=current_user.id,
        title=project.title,
        type=project.type
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    
    # Create content blocks based on project type
    if project.type == "docx":
        if not project.headers:
            raise HTTPException(status_code=400, detail="Headers required for docx projects")
        
        for i, header in enumerate(project.headers):
            content_block = ContentBlock(
                project_id=db_project.id,
                title=header,
                original_text="",
                sequence_order=i
            )
            db.add(content_block)
    
    elif project.type == "pptx":
        if project.slide_titles:
            slide_titles = project.slide_titles
        elif project.num_slides:
            slide_titles = [f"Slide {i+1}" for i in range(project.num_slides)]
        else:
            raise HTTPException(status_code=400, detail="Either slide_titles or num_slides required for pptx projects")
        
        for i, title in enumerate(slide_titles):
            content_block = ContentBlock(
                project_id=db_project.id,
                title=title,
                original_text="",
                sequence_order=i
            )
            db.add(content_block)
    
    db.commit()
    return {"id": db_project.id, "title": db_project.title, "type": db_project.type}

@app.get("/projects/{project_id}")
async def get_project(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    content_blocks = db.query(ContentBlock).filter(ContentBlock.project_id == project_id).order_by(ContentBlock.sequence_order).all()
    
    return {
        "id": project.id,
        "title": project.title,
        "type": project.type,
        "content_blocks": [
            {
                "id": block.id,
                "title": block.title,
                "original_text": block.original_text,
                "refined_text": block.refined_text,
                "sequence_order": block.sequence_order
            }
            for block in content_blocks
        ]
    }

# Content generation endpoints
@app.post("/generate/{project_id}")
async def generate_content(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    success = await generate_content_for_project(db, project_id)
    if not success:
        raise HTTPException(status_code=500, detail="Content generation failed")
    
    return {"message": "Content generated successfully"}

@app.post("/refine/{block_id}")
async def refine_block(block_id: int, refine_request: RefineRequest, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    block = db.query(ContentBlock).join(Project).filter(
        ContentBlock.id == block_id,
        Project.user_id == current_user.id
    ).first()
    
    if not block:
        raise HTTPException(status_code=404, detail="Content block not found")
    
    refined_text = await refine_content(block, refine_request.prompt)
    block.refined_text = refined_text
    db.commit()
    
    return {"message": "Content refined successfully", "refined_text": refined_text}

# Export endpoints
@app.get("/export/{project_id}")
async def export_project(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    content_blocks = db.query(ContentBlock).filter(ContentBlock.project_id == project_id).order_by(ContentBlock.sequence_order).all()
    
    if project.type == "docx":
        buffer = create_word_document(project.title, content_blocks)
        filename = f"{project.title}.docx"
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    elif project.type == "pptx":
        buffer = create_powerpoint_presentation(project.title, content_blocks)
        filename = f"{project.title}.pptx"
        media_type = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    else:
        raise HTTPException(status_code=400, detail="Invalid project type")
    
    return StreamingResponse(
        buffer,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

# Serve the frontend
@app.get("/")
async def serve_frontend():
    return {"message": "AI Document Authoring Platform API is running. Access the frontend at /static/index.html"}

if __name__ == "__main__":
    import uvicorn
    import sys
    import argparse
    
    # Allow port configuration from command line
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000, help="Port to run the server on")
    args = parser.parse_args()
    
    print(f"Starting AI Document Authoring Platform on port {args.port}")
    uvicorn.run(app, host="0.0.0.0", port=args.port)