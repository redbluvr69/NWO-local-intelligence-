
"""
Local Cognitive Architecture - Document Processor
Handles parsing, chunking, and preprocessing of source documents.
"""
import os
import re
from typing import List, Dict, Any
from pathlib import Path

try:
    from pypdf import PdfReader
    HAS_PDF = True
except ImportError:
    HAS_PDF = False

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

class DocumentProcessor:
    """Parse and chunk documents for ingestion."""

    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 128):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def load_document(self, file_path: str) -> str:
        """Load document text from various formats."""
        ext = Path(file_path).suffix.lower()

        if ext == '.txt' or ext == '.md':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()

        elif ext == '.pdf' and HAS_PDF:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text

        elif ext == '.docx' and HAS_DOCX:
            doc = Document(file_path)
            return "\n".join([para.text for para in doc.paragraphs])

        elif ext == '.html':
            try:
                from bs4 import BeautifulSoup
                with open(file_path, 'r', encoding='utf-8') as f:
                    soup = BeautifulSoup(f.read(), 'html.parser')
                    return soup.get_text(separator='\n')
            except ImportError:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()

        else:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()

    def chunk_text(self, text: str, source_id: str = "unknown") -> List[Dict[str, Any]]:
        """Split text into overlapping chunks with metadata."""
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip()

        # Sentence-aware chunking
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        current_chunk = []
        current_length = 0

        for i, sentence in enumerate(sentences):
            sentence_len = len(sentence)

            if current_length + sentence_len > self.chunk_size and current_chunk:
                # Store chunk
                chunk_text = ' '.join(current_chunk)
                chunks.append({
                    "text": chunk_text,
                    "index": len(chunks),
                    "metadata": {
                        "source_id": source_id,
                        "sentence_start": max(0, i - len(current_chunk)),
                        "sentence_end": i,
                        "char_length": len(chunk_text)
                    }
                })

                # Overlap: keep last N sentences for context continuity
                overlap_sentences = current_chunk[-2:] if len(current_chunk) >= 2 else current_chunk[-1:]
                current_chunk = overlap_sentences + [sentence]
                current_length = sum(len(s) for s in current_chunk)
            else:
                current_chunk.append(sentence)
                current_length += sentence_len

        # Add remaining
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append({
                "text": chunk_text,
                "index": len(chunks),
                "metadata": {
                    "source_id": source_id,
                    "sentence_start": max(0, len(sentences) - len(current_chunk)),
                    "sentence_end": len(sentences),
                    "char_length": len(chunk_text)
                }
            })

        return chunks

    def process_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Full pipeline: load -> chunk."""
        source_id = os.path.basename(file_path)
        text = self.load_document(file_path)
        return self.chunk_text(text, source_id)

    def process_directory(self, directory: str, extensions: tuple = None) -> Dict[str, List[Dict]]:
        """Process all matching files in a directory."""
        exts = extensions or ('.txt', '.pdf', '.md', '.docx', '.html')
        results = {}

        for file in Path(directory).glob('*'):
            if file.suffix.lower() in exts:
                try:
                    results[file.name] = self.process_file(str(file))
                    print(f"[Processor] Processed: {file.name} ({len(results[file.name])} chunks)")
                except Exception as e:
                    print(f"[Processor] Error processing {file.name}: {e}")

        return results
