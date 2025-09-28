import google.generativeai as genai
from typing import List, Dict, Any
import json
from config import Config

class RAGSystem:
    def __init__(self):
        """Initializes the RAG system with the Gemini model."""
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.context_store = []

    def add_data_context(self, data_summary: str, metadata: Dict, data_sample: str):
        """Stores the data context that the LLM will use."""
        self.context_store = [
            f"Data Summary: {data_summary}",
            f"Data Metadata: {json.dumps(metadata)}",
            f"Data Sample:\n{data_sample}"
        ]

    def _load_prompt_template(self) -> str:
        """Loads the chart generation prompt template from a file."""
        try:
            with open("D:/project/DVT/DVT gem/prompts/chart_generation_prompt.txt", 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            print("ERROR: Chart generation prompt template not found!")
            # Return a basic fallback prompt
            return "Generate a JSON chart configuration for: {query}"

    def generate_chart_config(self, query: str, dataset_name: str) -> Dict:
        """Generates a chart configuration JSON by querying the LLM."""
        if not self.context_store:
            return {"error": "No data context has been added. Please analyze a file first."}

        context_text = "\n".join(self.context_store)
        prompt_template = self._load_prompt_template()
        prompt = prompt_template.format(context=context_text, query=query)

        print("\n--- Sending Prompt to LLM ---")
        print(prompt[:500] + "...") # Print first 500 chars of the prompt for debugging

        try:
            response = self.model.generate_content(prompt)
            config_text = response.text
            
            # Clean the response to extract only the JSON object
            start = config_text.find('{')
            end = config_text.rfind('}') + 1
            if start == -1 or end == 0:
                raise ValueError("No JSON object found in the LLM response.")
            
            config_json_str = config_text[start:end]
            chart_config = json.loads(config_json_str)
            
            # The LLM doesn't know the file name, so we inject it here.
            chart_config['dataset'] = dataset_name
            
            print("\n--- Received Chart Configuration ---")
            print(chart_config)
            return chart_config

        except Exception as e:
            print(f"\n--- Error Generating Chart Config ---")
            print(f"An error occurred: {e}")
            print(f"LLM raw response was:\n{response.text if 'response' in locals() else 'No response'}")
            return {"error": str(e)}
