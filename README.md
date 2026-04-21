# 📄 AI-Powered Document Validator

A college-level project that uses **LangChain + Google Gemini API + Streamlit** to intelligently validate and analyze documents.

## Features

- 📤 Upload PDF or DOCX documents
- 🤖 AI-powered document classification (Resume, Code, Academic, General)
- ✨ Specialized validation agents for each document type
- 📊 Detailed feedback with validation scores, strengths, problems, and suggestions
- 🎯 Shows classification confidence

## Tech Stack

- **Python 3.8+**
- **Streamlit** — Web UI
- **LangChain + Google Gemini API** — LLM and agentic workflow
- **PyPDF2** — PDF text extraction
- **python-docx** — DOCX text extraction
- **python-dotenv** — Environment variable management

## Setup & Installation

### 1. Clone/Navigate to Project

```bash
cd /path/to/doc_validator
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Google API Key

- Get a free **Google Gemini API key** from [Google AI Studio](https://aistudio.google.com/app/apikey)
- Copy `.env.example` to `.env`:
  ```bash
  cp .env.example .env
  ```
- Edit `.env` and add your API key:
  ```
  GOOGLE_API_KEY=your_actual_api_key_here
  ```

### 5. Run the App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## Usage

1. **Upload a Document** — Click "Choose a file" and select a PDF or DOCX
2. **Click "Validate Document"** — The AI will:
   - Classify the document type
   - Run a specialized validator
   - Return a detailed analysis
3. **Review Results** — See your validation score, strengths, problems, and suggestions

## Project Structure

```
doc_validator/
├── app.py                 # Main Streamlit app + all agent logic
├── requirements.txt       # Python dependencies
├── .env.example           # Template for environment variables
├── .env                   # Your API key (create from .env.example)
└── README.md              # This file
```

## How It Works

### 1. **Document Classification (Router Agent)**
   - Takes the first 2000 characters of the document
   - Uses Gemini to classify into: Resume, Code Document, Academic Document, or General Document
   - Returns classification type and confidence score (0-100)

### 2. **Specialized Validators**
   - **Resume Validator** — Checks contact info, skills, experience, grammar, professional tone
   - **Code Validator** — Reviews comments, naming, structure, readability, best practices
   - **Academic Validator** — Evaluates title, abstract, conclusion, references, formal tone, logic
   - **General Validator** — Assesses grammar, clarity, completeness, structure, professionalism

### 3. **Validation Output**
   Each validator returns:
   - **Validation Score** (0-100)
   - **Strengths** (3+ bullet points)
   - **Problems Found** (issues identified)
   - **Suggestions to Improve** (actionable advice)
   - **Corrected Sample** (improved text snippet)

## Code Notes

- **Single-file design** (`app.py`) — Easy to understand and present for viva
- **No complex chains** — Uses simple `llm.invoke()` calls for clarity
- **Regex-based parsing** — Parses structured LLM responses into UI-ready sections
- **Caching** — LLM initialization is cached to avoid redundant API calls
- **Error handling** — Graceful fallbacks if API or parsing fails

## Customization

### Change Document Types
Edit the `classify_document()` function to modify supported categories.

### Adjust Validation Criteria
Edit the prompt strings in `validate_*()` functions to focus on different aspects.

### Use Different LLM Model
In `get_llm()`, change:
```python
model="gemini-1.5-flash"  # Change to gemini-1.5-pro or another model
```

## Troubleshooting

**❌ "GOOGLE_API_KEY not found"**
- Ensure `.env` file exists in the project root
- Verify the key is correctly set: `GOOGLE_API_KEY=your_key`

**❌ "Unsupported file format"**
- Only PDF and DOCX files are supported
- Ensure the file extension is correct

**❌ API Rate Limit**
- The free tier has limits. Wait a few minutes before retrying
- Upgrade to a paid plan for higher limits

## Demo Workflow

1. Find a sample resume (PDF or DOCX)
2. Upload it
3. Click "Validate Document"
4. View the classification, score, and suggestions
5. Try with different document types!

## Future Enhancements (Optional)

- Add support for .txt and .doc files
- Store validation history
- Compare documents side-by-side
- Export validation reports as PDF
- Fine-tune validators for specific industries

## Author

Created as a college-level NLP assignment project.

## License

Open source — use freely for learning and education.
