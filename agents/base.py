import os
import json
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from django.conf import settings


class BaseAgent(ABC):
    def __init__(self, agent_type: str, model_name: str):
        self.agent_type = agent_type
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.pipeline = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
    def load_model(self):
        if self.model is None:
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(
                    self.model_name,
                    token=settings.HUGGINGFACE_TOKEN,
                    trust_remote_code=True
                )
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    token=settings.HUGGINGFACE_TOKEN,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    device_map="auto" if self.device == "cuda" else None,
                    trust_remote_code=True
                )
                self.pipeline = pipeline(
                    "text-generation",
                    model=self.model,
                    tokenizer=self.tokenizer,
                    device=self.device
                )
            except Exception as e:
                print(f"Error loading model {self.model_name}: {str(e)}")
                raise
    
    def generate_response(self, prompt: str, max_length: int = 2048, temperature: float = 0.7) -> str:
        if self.pipeline is None:
            self.load_model()
        
        try:
            result = self.pipeline(
                prompt,
                max_length=max_length,
                temperature=temperature,
                top_p=0.9,
                do_sample=True,
                num_return_sequences=1
            )
            return result[0]['generated_text'][len(prompt):].strip()
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        pass
    
    @abstractmethod
    def execute(self, task_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    def format_prompt(self, task_description: str, context: Dict[str, Any]) -> str:
        system_prompt = self.get_system_prompt()
        context_str = json.dumps(context, indent=2)
        
        prompt = f"""<|system|>
{system_prompt}
<|end|>
