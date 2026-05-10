"""Partner Extraction Agent using Ollama."""
import json
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from ollama import Client
from config import OLLAMA_HOST, OLLAMA_MODEL

class RelationshipModel(BaseModel):
    partner_name: str = Field(description="Name of the partner company")
    relation_type: str = Field(description="Type of relationship: supplier, customer, competitor, licensing, joint_venture")
    evidence_text: str = Field(description="The exact sentence or short summary from the text proving this relationship")
    confidence: float = Field(description="Confidence score from 0.0 to 1.0")

class ExtractionResult(BaseModel):
    relationships: List[RelationshipModel]

class PartnerExtractor:
    def __init__(self):
        self.client = Client(host=OLLAMA_HOST)
        self.model = OLLAMA_MODEL

    def extract(self, company_name: str, text: str) -> List[Dict[str, Any]]:
        """Extract partner relationships from text using Ollama's structured output."""
        prompt = f"""
        You are an expert financial analyst. Read the following text about {company_name} and extract any business relationships (suppliers, customers, competitors, partners).
        Return ONLY valid JSON matching the schema provided.
        
        Text:
        {text[:4000]} # Limit text length for local models
        """

        try:
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                format=ExtractionResult.model_json_schema(),
                options={"temperature": 0.0} # Low temperature for factual extraction
            )
            
            result = json.loads(response['message']['content'])
            return result.get("relationships", [])
        except Exception as e:
            print(f"Error extracting partners: {e}")
            return []
