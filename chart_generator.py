import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any
import os

class ChartGenerator:
    """Generates and saves a chart based on a JSON configuration."""

    def _apply_aggregation(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """Applies aggregation to the data if specified in the config."""
        y_agg = config.get('y_axis', {}).get('aggregation', 'none')
        x_col = config.get('x_axis', {}).get('column')
        y_col = config.get('y_axis', {}).get('column')

        if y_agg not in ['none', None] and x_col and y_col:
            print(f"Aggregating '{y_col}' by '{x_col}' using '{y_agg}'")
            if x_col not in df.columns or y_col not in df.columns:
                raise ValueError(f"Column not found in dataset. X='{x_col}', Y='{y_col}'")
            return df.groupby(x_col)[y_col].agg(y_agg).reset_index()
        
        return df

    def generate_chart(self, config: Dict[str, Any], output_path: str = "output_chart.png") -> str:
        """
        Generates a chart from a configuration dict and saves it as an image.
        Returns the path to the saved chart or an error message.
        """
        try:
            chart_type = config.get("chart_type")
            dataset_path = config.get("dataset")
            x_axis_col = config.get("x_axis", {}).get("column")
            y_axis_col = config.get("y_axis", {}).get("column")
            title = config.get("title", "Generated Chart")

            if not all([chart_type, dataset_path, x_axis_col, y_axis_col]):
                return f"Error: Invalid configuration. Missing one of: chart_type, dataset, x_axis, y_axis."

            base_dir = os.path.dirname(__file__)
            full_dataset_path = os.path.join(base_dir, dataset_path)
            
            if not os.path.exists(full_dataset_path):
                 return f"Error: Dataset file not found at {full_dataset_path}"

            if full_dataset_path.endswith('.csv'):
                try:
                    df = pd.read_csv(full_dataset_path, encoding='utf-8')
                except UnicodeDecodeError:
                    df = pd.read_csv(full_dataset_path, encoding='latin1')
            elif full_dataset_path.endswith('.xlsx'):
                df = pd.read_excel(full_dataset_path)
            else:
                return f"Error: Unsupported file type in chart generator: {dataset_path}"
            
            plot_df = self._apply_aggregation(df, config)

            # Sort and limit the data for top/bottom N charts
            limit = config.get('limit')
            sort_by = config.get('sort_by')
            order = config.get('order', 'descending')

            if sort_by and limit and isinstance(limit, int):
                sort_col = y_axis_col if sort_by == 'y_axis' else x_axis_col
                if sort_col in plot_df.columns:
                    ascending = order == 'ascending'
                    plot_df = plot_df.sort_values(by=sort_col, ascending=ascending).head(limit)

            sns.set_theme(style="whitegrid")
            plt.figure(figsize=(12, 7))

            if chart_type == "bar":
                sns.barplot(x=x_axis_col, y=y_axis_col, data=plot_df)
            elif chart_type == "line":
                sns.lineplot(x=x_axis_col, y=y_axis_col, data=plot_df)
            elif chart_type == "scatter":
                z_axis_col = config.get("z_axis", {}).get("column")
                if z_axis_col: # 3D Scatter
                    fig = plt.figure(figsize=(10, 8))
                    ax = fig.add_subplot(111, projection='3d')
                    ax.scatter(df[x_axis_col], df[y_axis_col], df[z_axis_col])
                    ax.set_xlabel(x_axis_col)
                    ax.set_ylabel(y_axis_col)
                    ax.set_zlabel(z_axis_col)
                else: # 2D Scatter
                    sns.scatterplot(x=x_axis_col, y=y_axis_col, data=plot_df)
            elif chart_type == "pie":
                data_for_pie = plot_df.set_index(x_axis_col)[y_axis_col]
                plt.pie(data_for_pie, labels=data_for_pie.index, autopct='%1.1f%%', startangle=90)
                plt.ylabel('') # Hide y-label for pie charts
            else:
                return f"Error: Unsupported chart type '{chart_type}'."

            plt.title(title, fontsize=16)
            plt.xlabel(x_axis_col, fontsize=12)
            plt.ylabel(y_axis_col, fontsize=12)
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()

            full_output_path = os.path.join(base_dir, output_path)
            plt.savefig(full_output_path)
            plt.close()
            
            print(f"\n--- Chart Generated ---")
            print(f"Chart saved to: {full_output_path}")
            return full_output_path

        except Exception as e:
            plt.close()
            return f"Error generating chart: {e}"