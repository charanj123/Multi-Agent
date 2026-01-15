import os
from typing import Dict, Any, List, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from django.conf import settings
from .models import ProjectMemory, AgentMemory, DocumentStore


class VectorMemoryStore:
    def __init__(self):
        self.chroma_client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=settings.CHROMA_PERSIST_DIR
        ))
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.collections = {}
    
    def _get_collection(self, collection_name: str):
        if collection_name not in self.collections:
            self.collections[collection_name] = self.chroma_client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        return self.collections[collection_name]
    
    def create_project_memory(self, project_id: int, initial_data: Dict[str, Any]):
        collection = self._get_collection(f"project_{project_id}")
        
        content = f"""
Project: {initial_data.get('name')}
Description: {initial_data.get('description')}
Requirements: {initial_data.get('requirements')}
"""
        
        embedding = self.embedding_model.encode(content).tolist()
        
        collection.add(
            embeddings=[embedding],
            documents=[content],
            metadatas=[{
                'phase': 'initialization',
                'type': 'project_info'
            }],
            ids=[f"project_{project_id}_init"]
        )
        
        ProjectMemory.objects.create(
            project_id=project_id,
            phase='initialization',
            content_type='project_info',
            content=content,
            vector_id=f"project_{project_id}_init",
            metadata=initial_data
        )
    
    def store_phase_output(self, project_id: int, phase: str, output_data: Dict[str, Any]):
        collection = self._get_collection(f"project_{project_id}")
        
        content = f"Phase: {phase}\nOutput: {output_data.get('output', '')}"
        
        embedding = self.embedding_model.encode(content).tolist()
        vector_id = f"project_{project_id}_{phase}"
        
        collection.add(
            embeddings=[embedding],
            documents=[content],
            metadatas=[{
                'phase': phase,
                'type': 'phase_output'
            }],
            ids=[vector_id]
        )
        
        ProjectMemory.objects.create(
            project_id=project_id,
            phase=phase,
            content_type='phase_output',
            content=content,
            vector_id=vector_id,
            metadata=output_data
        )
    
    def query_project_memory(self, project_id: int, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        try:
            collection = self._get_collection(f"project_{project_id}")
            query_embedding = self.embedding_model.encode(query).tolist()
            
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            return [
                {
                    'content': doc,
                    'metadata': meta,
                    'distance': dist
                }
                for doc, meta, dist in zip(
                    results['documents'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )
            ]
        except Exception as e:
            print(f"Error querying project memory: {str(e)}")
            return []
    
    def store_agent_memory(self, agent_type: str, memory_type: str, content: str, metadata: Dict[str, Any]):
        collection = self._get_collection(f"agent_{agent_type}")
        
        embedding = self.embedding_model.encode(content).tolist()
        vector_id = f"agent_{agent_type}_{memory_type}_{len(collection.get()['ids'])}"
        
        collection.add(
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata],
            ids=[vector_id]
        )
        
        AgentMemory.objects.create(
            agent_type=agent_type,
            memory_type=memory_type,
            content=content,
            vector_id=vector_id,
            metadata=metadata
        )
    
    def store_document(self, project_id: int, document_type: str, title: str, 
                      content: str, file_path: str = '', metadata: Dict[str, Any] = None):
        collection = self._get_collection(f"project_{project_id}_docs")
        
        chunks = self._chunk_document(content)
        embeddings = [self.embedding_model.encode(chunk).tolist() for chunk in chunks]
        
        vector_ids = []
        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            vector_id = f"doc_{project_id}_{document_type}_{idx}"
            vector_ids.append(vector_id)
            
            collection.add(
                embeddings=[embedding],
                documents=[chunk],
                metadatas=[{
                    'document_type': document_type,
                    'title': title,
                    'chunk_index': idx
                }],
                ids=[vector_id]
            )
        
        DocumentStore.objects.create(
            project_id=project_id,
            document_type=document_type,
            title=title,
            content=content,
            file_path=file_path,
            vector_ids=vector_ids,
            metadata=metadata or {}
        )
    
    def _chunk_document(self, text: str, chunk_size: int = 500) -> List[str]:
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size):
            chunks.append(' '.join(words[i:i + chunk_size]))
        return chunks
    
    def query_documents(self, project_id: int, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        try:
            collection = self._get_collection(f"project_{project_id}_docs")
            query_embedding = self.embedding_model.encode(query).tolist()
            
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            return [
                {
                    'content': doc,
                    'metadata': meta,
                    'distance': dist
                }
                for doc, meta, dist in zip(
                    results['documents'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )
            ]
        except Exception as e:
            print(f"Error querying documents: {str(e)}")
            return []
