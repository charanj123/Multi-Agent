from typing import Dict, Any, List, Optional
import json
from .base_agent_complete import BaseAgent
from memory.document_ingestion import DocumentIngestionEngine


class DocumentGroundedAgent(BaseAgent):
    """
    Enhanced base agent that grounds all outputs in uploaded documents.
    All specialized agents should inherit from this instead of BaseAgent.
    """
    
    def __init__(self, agent_type: str, model_name: str):
        super().__init__(agent_type, model_name)
        self.document_engine = None
        self.validation_enabled = True
        self.strict_mode = True  # Reject outputs not supported by documents
    
    def set_project_context(self, project_id: int):
        """Initialize document engine for project."""
        self.document_engine = DocumentIngestionEngine(project_id)
    
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute task with document grounding and validation.
        """
        if not self.document_engine:
            return {
                'status': 'error',
                'error': 'Document engine not initialized. Call set_project_context first.'
            }
        
        # STEP 1: Query relevant documents
        document_context = self._gather_document_context(task_data, context)
        
        if not document_context['documents'] and self.strict_mode:
            return {
                'status': 'blocked',
                'reason': 'No relevant documentation found. Cannot proceed in strict mode.',
                'suggestion': 'Upload relevant documentation or disable strict mode.'
            }
        
        # STEP 2: Enhance prompt with document context
        enhanced_context = {**context, 'document_context': document_context}
        
        # STEP 3: Execute with document-enhanced prompt
        result = self._execute_with_documents(task_data, enhanced_context)
        
        # STEP 4: Validate output against documents
        if self.validation_enabled and result.get('status') != 'error':
            validation = self._validate_output(result, document_context)
            result['validation'] = validation
            
            if not validation['valid'] and self.strict_mode:
                result['status'] = 'blocked'
                result['blocking_reason'] = 'Output validation failed'
        
        # STEP 5: Add document references to output
        result['document_references'] = self._extract_references(document_context)
        
        return result
    
    def _gather_document_context(self, task_data: Dict[str, Any], 
                                context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Gather relevant documents for the current task.
        """
        # Determine what to query based on agent type and task
        queries = self._generate_document_queries(task_data, context)
        
        # Determine relevant document types
        doc_types = self._get_relevant_document_types()
        
        # Query documents with high priority threshold
        all_documents = []
        for query in queries:
            docs = self.document_engine.query_documents(
                query=query,
                document_types=doc_types,
                top_k=3,
                min_priority=70  # Only high-priority docs
            )
            all_documents.extend(docs)
        
        # Deduplicate by document ID
        seen = set()
        unique_docs = []
        for doc in all_documents:
            doc_id = doc.get('metadata', {}).get('file_name')
            if doc_id and doc_id not in seen:
                seen.add(doc_id)
                unique_docs.append(doc)
        
        return {
            'queries': queries,
            'documents': unique_docs,
            'total_found': len(unique_docs),
            'coverage': 'full' if unique_docs else 'none'
        }
    
    def _generate_document_queries(self, task_data: Dict[str, Any], 
                                  context: Dict[str, Any]) -> List[str]:
        """
        Generate queries to find relevant documentation.
        Override in subclasses for agent-specific queries.
        """
        queries = []
        
        # Add task description
        if 'description' in task_data:
            queries.append(task_data['description'])
        
        # Add requirements
        if 'requirements' in context:
            req = context['requirements']
            if isinstance(req, dict):
                if 'features' in req:
                    queries.extend([f"implement {feature}" for feature in req.get('features', [])])
        
        return queries[:5]  # Limit queries
    
    def _get_relevant_document_types(self) -> List[str]:
        """
        Get document types relevant to this agent.
        Override in subclasses.
        """
        return ['api_reference', 'architecture', 'requirements', 'specification', 'technical_doc']
    
    def _execute_with_documents(self, task_data: Dict[str, Any], 
                                enhanced_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute task with document-enhanced context.
        Override this method in subclasses to implement agent-specific logic.
        """
        # Build prompt with document context
        prompt = self._build_document_grounded_prompt(task_data, enhanced_context)
        
        # Generate response
        response = self.generate_response(prompt, max_length=3072, temperature=0.7)
        
        return {
            'status': 'completed',
            'output': response,
            'prompt_length': len(prompt)
        }
    
    def _build_document_grounded_prompt(self, task_data: Dict[str, Any], 
                                       context: Dict[str, Any]) -> str:
        """
        Build prompt that includes document context.
        """
        system_prompt = self.get_system_prompt()
        
        # Extract document context
        doc_context = context.get('document_context', {})
        documents = doc_context.get('documents', [])
        
        # Build document section
        doc_section = "\n\n=== AUTHORITATIVE DOCUMENTATION ===\n"
        doc_section += "The following information is from uploaded documents and is THE SOURCE OF TRUTH:\n\n"
        
        for idx, doc in enumerate(documents[:5], 1):  # Limit to top 5
            metadata = doc.get('metadata', {})
            content = doc.get('content', '')[:500]  # Limit content
            
            doc_section += f"[Document {idx}: {metadata.get('file_name', 'Unknown')} "
            doc_section += f"(Priority: {metadata.get('priority', 0)})]\n"
            doc_section += f"{content}\n\n"
        
        if not documents:
            doc_section += "WARNING: No authoritative documentation found for this task.\n"
            doc_section += "Proceed with caution and use best practices.\n\n"
        
        # Build task section
        task_section = f"\n\n=== TASK ===\n"
        task_section += f"Description: {task_data.get('description', 'Not provided')}\n"
        
        # Build context section
        context_str = json.dumps({k: v for k, v in context.items() if k != 'document_context'}, indent=2)
        context_section = f"\n\n=== PROJECT CONTEXT ===\n{context_str}\n"
        
        # Combine
        full_prompt = f"{system_prompt}\n{doc_section}{task_section}{context_section}\n\n"
        full_prompt += "Generate your response based STRICTLY on the documentation provided above.\n"
        full_prompt += "Include references to documents you used.\n"
        full_prompt += "If documentation is insufficient, state what information is missing.\n\n"
        full_prompt += "Response:"
        
        return full_prompt
    
    def _validate_output(self, result: Dict[str, Any], 
                        document_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate agent output against document knowledge.
        """
        output = result.get('output', '')
        
        # Generate validation queries from output
        validation_queries = self._generate_validation_queries(output)
        
        # Validate against documents
        validation = self.document_engine.validate_against_documents(
            agent_output=output,
            validation_queries=validation_queries
        )
        
        return validation
    
    def _generate_validation_queries(self, output: str) -> List[str]:
        """
        Generate queries to validate output.
        Override in subclasses for agent-specific validation.
        """
        # Extract key phrases from output (simplified)
        queries = []
        
        # Look for API endpoints
        import re
        endpoints = re.findall(r'(GET|POST|PUT|DELETE|PATCH)\s+(/[\w/{}:-]+)', output)
        for method, path in endpoints[:3]:
            queries.append(f"{method} {path} API")
        
        # Look for function/class names
        functions = re.findall(r'def\s+(\w+)', output)
        for func in functions[:3]:
            queries.append(f"function {func}")
        
        # Look for imports
        imports = re.findall(r'import\s+([\w.]+)', output)
        for imp in imports[:3]:
            queries.append(f"library {imp}")
        
        return queries[:5]
    
    def _extract_references(self, document_context: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Extract document references used in this execution.
        """
        documents = document_context.get('documents', [])
        
        references = []
        for doc in documents:
            metadata = doc.get('metadata', {})
            references.append({
                'document': metadata.get('file_name', 'Unknown'),
                'type': metadata.get('document_type', 'general'),
                'priority': metadata.get('priority', 0),
                'version': metadata.get('version', 'N/A')
            })
        
        return references
    
    def enable_strict_mode(self):
        """Enable strict document grounding (blocks execution without docs)."""
        self.strict_mode = True
    
    def disable_strict_mode(self):
        """Disable strict mode (allows execution without docs)."""
        self.strict_mode = False
    
    def enable_validation(self):
        """Enable output validation against documents."""
        self.validation_enabled = True
    
    def disable_validation(self):
        """Disable output validation."""
        self.validation_enabled = False
