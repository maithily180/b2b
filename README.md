# Build2Break (b2b) - PDF to Video Converter

An AI pipeline that converts PDFs into short, doodle-style educational videos for the IIIT Hyderabad hackathon.

## 🎯 Project Overview

**Build2Break (b2b)** is a system that transforms educational PDFs into engaging 60-second video shorts with:
- AI-powered content summarization using Gemini
- Structured scene generation for video creation
- Doodle-style visual prompts
- Modular architecture for team collaboration

## 🏗️ Architecture

The project is split into two branches for parallel development:

### 🧠 Parser Branch (Current Implementation)
- **PDF Upload & Extraction**: Handles PDF uploads and text extraction using PyMuPDF
- **Content Summarization**: Uses Gemini AI to convert text into 4-6 short scenes
- **Scene Generation**: Creates structured `scenes.json` with narration and visual prompts
- **API Endpoints**: RESTful API for PDF processing and scene retrieval

### 🎨 Animator Branch (Blank Stub)
- **Visual Generation**: Blank file ready for implementation
- **Audio Synthesis**: Blank file ready for implementation
- **Video Assembly**: Blank file ready for implementation
- **Animation Pipeline**: Ready for animator team to implement

## 📁 Project Structure

```
b2b/
├── app/
│   ├── main.py              # FastAPI application with integrated routes
│   ├── config.py            # Configuration and environment settings
│   ├── routes/
│   │   ├── parse_route.py   # Parser branch endpoints
│   │   └── generate_route.py # Animator branch endpoints (blank)
│   ├── core/
│   │   ├── extractor.py     # PDF text extraction
│   │   ├── summarizer.py    # Gemini AI scene generation
│   │   ├── visuals.py       # Visual generation (blank)
│   │   ├── narrator.py      # Audio generation (blank)
│   │   └── utils.py         # Utility functions
│   ├── uploads/             # PDF upload storage
│   ├── outputs/             # Generated scenes JSON
│   └── assets/              # Templates and resources
├── tests/                   # Test suites
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Gemini API key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd b2b
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

4. **Run the application**
   ```bash
   python app/main.py
   ```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

### Parser Endpoints

#### `POST /parse/pdf/`
Upload and parse a PDF file to generate scenes.

**Request**: Multipart form with PDF file
**Response**:
```json
{
  "file_id": "uuid",
  "file_name": "document.pdf",
  "scenes_file_path": "app/outputs/uuid.json",
  "scenes_count": 5,
  "status": "success"
}
```

#### `GET /parse/scenes/{file_id}`
Retrieve generated scenes for a processed PDF.

**Response**:
```json
{
  "file_id": "uuid",
  "scenes": [
    {
      "scene_id": 1,
      "narration": "The sun heats up the Earth.",
      "visual_prompt": "A simple doodle of the sun shining over the globe."
    }
  ],
  "metadata": {...}
}
```

### Animator Endpoints (Blank)

The animator branch files are currently blank and ready for implementation:
- `app/core/visuals.py` - Visual generation
- `app/core/narrator.py` - Audio generation  
- `app/routes/generate_route.py` - Video generation endpoints

## 🔄 Data Format

### Scenes JSON Structure
The shared data format between parser and animator branches:

```json
[
  {
    "scene_id": 1,
    "narration": "Brief narration text (8-12 seconds)",
    "visual_prompt": "Simple doodle-style visual description"
  },
  {
    "scene_id": 2,
    "narration": "Next scene narration",
    "visual_prompt": "Next visual description"
  }
]
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run parser tests only
pytest tests/test_parser.py

# Run integration tests
pytest tests/test_integration.py
```

## 🔧 Configuration

Key configuration options in `app/config.py`:

- `TARGET_VIDEO_DURATION`: Target video length (default: 60 seconds)
- `SCENES_COUNT`: Min/max scenes per video (default: 4-6)
- `MAX_FILE_SIZE`: Maximum PDF size (default: 50MB)
- `CORS_ORIGINS`: Allowed CORS origins

## 🤝 Team Collaboration

### Parser Branch Team
- Implement PDF processing and scene generation
- Focus on content extraction and AI summarization
- Ensure robust API endpoints for animator consumption

### Animator Branch Team
- Implement visual and audio generation
- Create video assembly pipeline
- Use `scenes.json` from parser branch

## 📋 Development Status

- ✅ **Parser Branch**: Fully implemented
  - PDF upload and extraction
  - Gemini AI integration
  - Scene generation
  - RESTful API endpoints
  - Comprehensive testing

- 🚧 **Animator Branch**: Blank stub
  - Visual generation (blank file)
  - Audio synthesis (blank file)
  - Video assembly (blank file)
  - Ready for animator team implementation

## 🎯 Next Steps

1. **For Parser Team**: Test with various PDF types and optimize scene generation
2. **For Animator Team**: Implement visual generation and video assembly
3. **Integration**: Connect both branches for end-to-end video generation
4. **Frontend**: Build user interface for PDF upload and video preview

## 📄 License

This project is developed for the IIIT Hyderabad hackathon.

## 👥 Contributors

- Parser Branch Team
- Animator Branch Team (Maithily)