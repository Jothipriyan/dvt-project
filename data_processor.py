import pandas as pd
from typing import Dict, Any
import os

class DataProcessor:
    """Analyzes a CSV or Excel file to generate a textual summary for an LLM."""

    def get_column_info(self, df: pd.DataFrame) -> str:
        """Generates a string describing columns and their data types."""
        column_info = []
        for column in df.columns:
            dtype = str(df[column].dtype)
            if "object" in dtype:
                col_type = "categorical (text)"
            elif "int" in dtype or "float" in dtype:
                col_type = "numerical"
            elif "datetime" in dtype:
                col_type = "datetime"
            else:
                col_type = dtype
            column_info.append(f"- '{column}' is a {col_type} column.")
        return "\n".join(column_info)

    def analyze_datafile(self, file_path: str) -> Dict[str, Any]:
        """
        Reads a CSV or Excel file and returns a dictionary containing a textual summary,
        metadata, and a sample of the data.
        """
        try:
            if file_path.endswith('.csv'):
                try:
                    df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip', engine='python')
                except UnicodeDecodeError:
                    print("UTF-8 decoding failed. Trying 'latin1' encoding as a fallback.")
                    df = pd.read_csv(file_path, encoding='latin1', on_bad_lines='skip', engine='python')
            elif file_path.endswith('.xlsx'):
                df = pd.read_excel(file_path)
            else:
                return {
                    "summary": f"Error: Unsupported file type. Only .csv and .xlsx are supported.",
                    "metadata": {},
                    "data_sample": ""
                }

            summary = (
                f"The dataset has {df.shape[0]} rows and {df.shape[1]} columns.\n"
                f"The columns are:\n{self.get_column_info(df)}"
            )

            metadata = {
                "row_count": df.shape[0],
                "column_count": df.shape[1],
                "columns": list(df.columns)
            }
            
            data_sample = df.head().to_string()

            return {
                "summary": summary,
                "metadata": metadata,
                "data_sample": data_sample
            }

        except FileNotFoundError:
            return {
                "summary": "Error: File not found.",
                "metadata": {},
                "data_sample": ""
            }
        except Exception as e:
            return {
                "summary": f"An error occurred: {e}",
                "metadata": {},
                "data_sample": ""
            }

if __name__ == '__main__':
    # This is an example of how to use the DataProcessor
    processor = DataProcessor()
    
    # Create a dummy CSV for testing
    dummy_data = {
        'Name': ['Alice', 'Bob', 'Charlie'],
        'Age': [25, 30, 35],
        'City': ['New York', 'Paris', 'London']
    }
    dummy_df = pd.DataFrame(dummy_data)
    dummy_csv_path = "sample_data.csv"
    dummy_df.to_csv(dummy_csv_path, index=False)
    
    analysis_result = processor.analyze_datafile(dummy_csv_path)
    
    print("--- Data Summary ---")
    print(analysis_result['summary'])
    print("\n--- Metadata ---")
    print(analysis_result['metadata'])
    print("\n--- Data Sample ---")
    print(analysis_result['data_sample'])