"""Investment Memo Generator using Ollama."""
from ollama import Client
from config import OLLAMA_HOST, OLLAMA_MODEL

class MemoWriter:
    def __init__(self):
        self.client = Client(host=OLLAMA_HOST)
        self.model = OLLAMA_MODEL

    def generate(self, company_name: str, score_data: dict, news_items: list, filings: list) -> str:
        """Generate a Bull vs Bear investment memo."""
        
        # Format the context
        news_text = "\n".join([f"- {n['title']}: {n['summary']}" for n in news_items[:5]])
        
        prompt = f"""
        You are a top-tier hedge fund analyst. Write a concise, professional investment memo for {company_name}.
        
        Use the following data:
        Overall Score: {score_data.get('overall_score', 'N/A')}
        Quality Score: {score_data.get('quality', 'N/A')}
        Valuation Score: {score_data.get('valuation', 'N/A')}
        
        Recent News:
        {news_text}
        
        Structure your memo with these exact markdown headers:
        # Investment Memo: {company_name}
        ## Executive Summary
        ## The Bull Case
        ## The Bear Case
        ## Conclusion
        """

        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional financial analyst. Write concisely."},
                    {"role": "user", "content": prompt}
                ],
                options={"temperature": 0.4} 
            )
            return response['message']['content']
        except Exception as e:
            return f"Error generating memo: {e}"
