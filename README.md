# AI-Assisted Document Authoring Platform

A complete full-stack application for AI-assisted document and presentation creation using FastAPI, SQLite, and vanilla JavaScript.

## Features

- **User Authentication**: JWT-based login and registration
- **Document Creation**: Create Word documents with section headers
- **Presentation Creation**: Create PowerPoint presentations with slide titles
- **AI Content Generation**: Mock Google Gemini API integration (replace with real API key)
- **Content Refinement**: AI-assisted text refinement (shorter, longer, formal, etc.)
- **Export Functionality**: Download as .docx or .pptx files
- **Modern UI**: Clean, responsive interface with gradient backgrounds

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

3. Open your browser and navigate to:
```
http://localhost:8000/static/index.html
```

## Usage

1. **Register/Login**: Create a new account or login with existing credentials
2. **Create Project**: Click "New Project" and choose between Document or Presentation
3. **Add Content**: 
   - For documents: Add section headers
   - For presentations: Add slide titles or specify number of slides
4. **Generate Content**: Click "Generate Content" to create AI-generated text
5. **Refine Content**: Select a section, edit manually, or use AI refinement
6. **Export**: Download your completed document as .docx or .pptx

## API Endpoints

- `POST /register` - User registration
- `POST /login` - User login
- `GET /projects` - Get user's projects
- `POST /projects` - Create new project
- `GET /projects/{id}` - Get project details
- `POST /generate/{project_id}` - Generate AI content
- `POST /refine/{block_id}` - Refine content block
- `GET /export/{project_id}` - Export project as file

## File Structure

```
├── main.py              # Main FastAPI application
├── models.py            # SQLAlchemy database models
├── auth.py              # JWT authentication logic
├── ai_service.py        # AI content generation service
├── export_docx.py       # Word document export
├── export_pptx.py       # PowerPoint export
├── requirements.txt     # Python dependencies
├── static/
│   └── index.html      # Frontend application
└── ai_document_platform.db  # SQLite database (created on first run)
```

## AI Integration

The application includes a mock Gemini API function in `ai_service.py`. To use the real Google Gemini API:

1. Get your API key from Google AI Studio
2. Replace the `mock_gemini_api` function with actual API calls
3. Update the `requirements.txt` to include the Google AI SDK if needed

## Database

The application uses SQLite for simplicity. The database includes three tables:
- **users**: User accounts with username and password hash
- **projects**: User projects with title and type (docx/pptx)
- **content_blocks**: Individual sections/slides with original and refined text

## Security Notes

- Change the `SECRET_KEY` in `auth.py` for production use
- Passwords are hashed using bcrypt
- JWT tokens expire after 30 minutes
- User authentication is required for all project operations

## Development

The application is designed to be modular and extensible:
- Add new export formats by creating additional export modules
- Extend the AI service to support different AI providers
- Enhance the frontend with additional features
- Add more content refinement options

## Troubleshooting

- **Port 8000 in use**: Change the port in `main.py`
- **Database locked**: Restart the application
- **CORS issues**: Ensure the frontend points to the correct API URL
- **Export failures**: Check that python-docx and python-pptx are properly installed