import os
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
import re
from datetime import datetime

try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

from .vector_store import VectorMemoryStore
from .models import DocumentStore


class DocumentIngestionEngine:
    """
    Ingests, parses, and indexes uploaded documents into the knowledge base.
    Serves as the PRIMARY SOURCE OF TRUTH for all agent operations.
    """
    
    SUPPORTED_FORMATS = ['.txt', '.md', '.pdf', '.json', '.py', '.js', '.ts', '.html', '.xml', '.yaml', '.yml', '.rst']
    
    def __init__(self, project_id: int):
        self.project_id = project_id
        self.vector_store = VectorMemoryStore()
        self.document_priority = {
            'api_reference': 100,
            'architecture': 95,
            'requirements': 90,
            'specification': 85,
            'design': 80,
            'technical_doc': 75,
            'code_example': 70,
            'research_paper': 65,
            'general': 50
        }
    
    def ingest_document(self, file_path: str, document_type: str = 'general', 
                       metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Ingest a single document into the knowledge base.
        
        Args:
            file_path: Path to the document
            document_type: Type of document (determines priority)
            metadata: Additional metadata
            
        Returns:
            Dictionary with ingestion results
        """
        if not os.path.exists(file_path):
            return {'success': False, 'error': 'File not found'}
        
        file_ext = Path(file_path).suffix.lower()
        if file_ext not in self.SUPPORTED_FORMATS:
            return {'success': False, 'error': f'Unsupported format: {file_ext}'}
        
        try:
            # Parse document
            content = self._parse_document(file_path, file_ext)
            
            if not content:
                return {'success': False, 'error': 'Empty or unreadable document'}
            
            # Extract metadata
            doc_metadata = self._extract_metadata(content, document_type, file_path)
            if metadata:
                doc_metadata.update(metadata)
            
            # Chunk document for better retrieval
            chunks = self._chunk_document(content, file_path)
            
            # Store in vector database with priority
            priority = self.document_priority.get(document_type, 50)
            doc_metadata['priority'] = priority
            doc_metadata['ingestion_time'] = datetime.utcnow().isoformat()
            
            # Store each chunk
            vector_ids = []
            for idx, chunk in enumerate(chunks):
                self.vector_store.store_document(
                    project_id=self.project_id,
                    document_type=document_type,
                    title=f"{Path(file_path).name} - Chunk {idx+1}",
                    content=chunk,
                    file_path=file_path,
                    metadata={**doc_metadata, 'chunk_index': idx, 'total_chunks': len(chunks)}
                )
            
            # Create structured record
            doc_record = DocumentStore.objects.create(
                project_id=self.project_id,
                document_type=document_type,
                title=Path(file_path).name,
                content=content,
                file_path=file_path,
                metadata=doc_metadata,
                vector_ids=vector_ids
            )
            
            return {
                'success': True,
                'document_id': doc_record.id,
                'chunks_created': len(chunks),
                'priority': priority,
                'type': document_type
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def ingest_directory(self, directory_path: str, recursive: bool = True) -> Dict[str, Any]:
        """
        Ingest all supported documents from a directory.
        
        Args:
            directory_path: Path to directory
            recursive: Whether to search subdirectories
            
        Returns:
            Summary of ingestion results
        """
        results = {
            'total': 0,
            'successful': 0,
            'failed': 0,
            'details': []
        }
        
        if recursive:
            files = list(Path(directory_path).rglob('*'))
        else:
            files = list(Path(directory_path).glob('*'))
        
        for file_path in files:
            if file_path.is_file() and file_path.suffix.lower() in self.SUPPORTED_FORMATS:
                results['total'] += 1
                
                # Infer document type from path/name
                doc_type = self._infer_document_type(str(file_path))
                
                result = self.ingest_document(str(file_path), doc_type)
                
                if result.get('success'):
                    results['successful'] += 1
                else:
                    results['failed'] += 1
                
                results['details'].append({
                    'file': str(file_path),
                    'result': result
                })
        
        return results
    
    def _parse_document(self, file_path: str, file_ext: str) -> str:
        """Parse document based on file type."""
        
        if file_ext == '.pdf':
            if PdfReader is None:
                raise ImportError("PyPDF2 required for PDF parsing")
            
            reader = PdfReader(file_path)
            content = []
            for page in reader.pages:
                content.append(page.extract_text())
            return '\n\n'.join(content)
        
        elif file_ext in ['.html', '.xml']:
            if BeautifulSoup is None:
                raise ImportError("beautifulsoup4 required for HTML/XML parsing")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                soup = BeautifulSoup(f.read(), 'html.parser')
                return soup.get_text()
        
        elif file_ext == '.json':
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convert JSON to readable text
                return json.dumps(data, indent=2)
        
        else:
            # Text-based files
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
    
    def _chunk_document(self, content: str, file_path: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Chunk document with overlap for better context preservation.
        
        Args:
            content: Document content
            file_path: Original file path (for context)
            chunk_size: Target chunk size in characters
            overlap: Overlap between chunks
            
        Returns:
            List of text chunks
        """
        # Add file metadata to first chunk
        header = f"Document: {Path(file_path).name}\n{'='*50}\n\n"
        
        # Split by paragraphs first
        paragraphs = re.split(r'\n\s*\n', content)
        
        chunks = []
        current_chunk = header if chunks == [] else ""
        
        for para in paragraphs:
            if len(current_chunk) + len(para) < chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                
                # Start new chunk with overlap
                if overlap > 0 and len(current_chunk) > overlap:
                    current_chunk = current_chunk[-overlap:] + para + "\n\n"
                else:
                    current_chunk = para + "\n\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks if chunks else [content]
    
    def _extract_metadata(self, content: str, document_type: str, file_path: str) -> Dict[str, Any]:
        """Extract metadata from document content."""
        
        metadata = {
            'file_name': Path(file_path).name,
            'file_extension': Path(file_path).suffix,
            'word_count': len(content.split()),
            'char_count': len(content),
            'document_type': document_type
        }
        
        # Extract common patterns
        # Version numbers
        version_match = re.search(r'[vV]ersion\s*:?\s*([\d.]+)', content)
        if version_match:
            metadata['version'] = version_match.group(1)
        
        # API endpoints (if API doc)
        if document_type in ['api_reference', 'specification']:
            endpoints = re.findall(r'(GET|POST|PUT|DELETE|PATCH)\s+(/[\w/{}:-]+)', content)
            if endpoints:
                metadata['api_endpoints'] = [f"{method} {path}" for method, path in endpoints]
        
        # Code language detection
        code_indicators = {
            'python': ['def ', 'import ', 'class ', '__init__'],
            'javascript': ['function ', 'const ', 'let ', 'var ', '=>'],
            'typescript': ['interface ', 'type ', 'enum '],
            'go': ['func ', 'package ', 'import '],
            'rust': ['fn ', 'impl ', 'trait ']
        }
        
        for lang, indicators in code_indicators.items():
            if any(indicator in content for indicator in indicators):
                metadata['primary_language'] = lang
                break
        
        return metadata
    
    def _infer_document_type(self, file_path: str) -> str:
        """Infer document type from path and name."""
        
        lower_path = file_path.lower()
        
        if any(keyword in lower_path for keyword in ['api', 'openapi', 'swagger', 'endpoint']):
            return 'api_reference'
        elif any(keyword in lower_path for keyword in ['architecture', 'design', 'system']):
            return 'architecture'
        elif any(keyword in lower_path for keyword in ['requirement', 'spec', 'specification']):
            return 'requirements'
        elif any(keyword in lower_path for keyword in ['example', 'sample', 'demo']):
            return 'code_example'
        elif any(keyword in lower_path for keyword in ['research', 'paper', 'study']):
            return 'research_paper'
        elif any(keyword in lower_path for keyword in ['doc', 'guide', 'manual']):
            return 'technical_doc'
        else:
            return 'general'
    
    def query_documents(self, query: str, document_types: Optional[List[str]] = None,
                       top_k: int = 5, min_priority: int = 0) -> List[Dict[str, Any]]:
        """
        Query documents with optional filtering by type and priority.
        
        Args:
            query: Search query
            document_types: Filter by document types
            top_k: Number of results
            min_priority: Minimum priority threshold
            
        Returns:
            List of relevant document chunks with metadata
        """
        # Query vector store
        results = self.vector_store.query_documents(self.project_id, query, top_k * 2)
        
        # Filter by type and priority
        filtered = []
        for result in results:
            metadata = result.get('metadata', {})
            
            # Check type filter
            if document_types and metadata.get('document_type') not in document_types:
                continue
            
            # Check priority filter
            if metadata.get('priority', 0) < min_priority:
                continue
            
            filtered.append(result)
        
        # Sort by priority, then relevance
        filtered.sort(key=lambda x: (
            -x.get('metadata', {}).get('priority', 0),
            x.get('distance', 999)
        ))
        
        return filtered[:top_k]
    
    def validate_against_documents(self, agent_output: str, validation_queries: List[str]) -> Dict[str, Any]:
        """
        Validate agent output against document knowledge base.
        
        Args:
            agent_output: Output from an agent
            validation_queries: Queries to check against documents
            
        Returns:
            Validation results with conflicts and references
        """
        results = {
            'valid': True,
            'conflicts': [],
            'supporting_evidence': [],
            'warnings': []
        }
        
        for query in validation_queries:
            docs = self.query_documents(query, top_k=3, min_priority=70)
            
            if not docs:
                results['warnings'].append(f"No high-priority documentation found for: {query}")
                continue
            
            # Check for contradictions (simplified - could use NLP)
            for doc in docs:
                content = doc.get('content', '')
                # Basic contradiction detection
                # In production, use semantic similarity or LLM-based validation
                
                results['supporting_evidence'].append({
                    'query': query,
                    'document': doc.get('metadata', {}).get('file_name', 'Unknown'),
                    'content_snippet': content[:200],
                    'priority': doc.get('metadata', {}).get('priority', 0)
                })
        
        return results
