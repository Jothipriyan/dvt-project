import argparse
import os
from data_processor import DataProcessor
from rag_system import RAGSystem
from chart_generator import ChartGenerator

def main(file_path: str, query: str):
    """
    The main orchestration function that runs the entire text-to-chart pipeline.
    """
    print(f"--- Starting analysis for file: {file_path} ---")
    
    # 1. Analyze the CSV data
    processor = DataProcessor()
    analysis = processor.analyze_datafile(file_path)
    
    if "Error" in analysis["summary"]:
        print(analysis["summary"])
        return

    print("--- Data analysis complete. ---")
    
    # 2. Initialize RAG system and provide it with data context
    rag = RAGSystem()
    rag.add_data_context(
        data_summary=analysis['summary'],
        metadata=analysis['metadata'],
        data_sample=analysis['data_sample']
    )
    
    print("--- RAG system context loaded. ---")

    # 3. Generate the chart configuration from the user query
    dataset_name = os.path.basename(file_path)
    chart_config = rag.generate_chart_config(query, dataset_name)
    
    if "error" in chart_config:
        print(f"Failed to generate chart config: {chart_config['error']}")
        return
        
    print("--- Chart configuration generated successfully. ---")

    # 4. Generate the actual chart image
    generator = ChartGenerator()
    output_file = "generated_chart.png"
    result_path = generator.generate_chart(chart_config, output_file)
    
    if "Error" in result_path:
        print(result_path)
    else:
        print(f"\nSUCCESS: Your chart has been generated and saved to:\n{result_path}")


if __name__ == "__main__":
    # Set up the command-line interface
    parser = argparse.ArgumentParser(description="Generate a data visualization from a CSV file and a natural language query.")
    parser.add_argument("--file", type=str, required=True, help="The absolute path to the CSV file to analyze.")
    parser.add_argument("--query", type=str, required=True, help="The natural language query describing the chart you want.")
    
    args = parser.parse_args()
    
    # We need to create a sample CSV to make this runnable
    # The data_processor.py already creates one, so we're good to go.
    
    main(args.file, args.query)