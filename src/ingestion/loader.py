"""Document loaders for various file formats."""

import os
from pathlib import Path
from typing import Optional


def load_document(file_path: str) -> str:
    """
    Load document content from various file formats.
    
    Args:
        file_path: Path to the document file
        
    Returns:
        Document text content
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file format is not supported
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    suffix = path.suffix.lower()
    
    # Text files
    if suffix in ['.txt', '.md', '.rst']:
        return _load_text(path)
    
    # PDF files
    elif suffix == '.pdf':
        return _load_pdf(path)
    
    # HTML files
    elif suffix in ['.html', '.htm']:
        return _load_html(path)
    
    # JSON files
    elif suffix == '.json':
        return _load_json(path)
    
    else:
        raise ValueError(f"Unsupported file format: {suffix}")


def _load_text(path: Path) -> str:
    """Load plain text file."""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def _load_pdf(path: Path) -> str:
    """Load PDF file (requires PyPDF2 or similar)."""
    try:
        import PyPDF2
        text = []
        with open(path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text.append(page.extract_text())
        return '\n\n'.join(text)
    except ImportError:
        raise ImportError("PyPDF2 is required for PDF support. Install with: pip install PyPDF2")


def _load_html(path: Path) -> str:
    """Load HTML file and extract text."""
    try:
        from bs4 import BeautifulSoup
        with open(path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f.read(), 'html.parser')
            return soup.get_text(separator='\n', strip=True)
    except ImportError:
        raise ImportError("beautifulsoup4 is required for HTML support. Install with: pip install beautifulsoup4")


def _load_json(path: Path) -> str:
    """Load JSON file and convert to text."""
    import json
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        return json.dumps(data, indent=2)
