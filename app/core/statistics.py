"""Statistical analysis service for CSV data processing."""

import pandas as pd
import numpy as np
from typing import Dict, List
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class StatisticsAnalyzer:
    """Analyzer for statistical data from CSV files."""
    
    def __init__(self):
        """Initialize statistics analyzer."""
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def analyze_csv(self, file_path: str) -> Dict:
        """
        Analyze CSV file and generate comprehensive statistics.
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            Dictionary with summary statistics and plot data
        """
        try:
            # Read CSV
            df = pd.read_csv(file_path)
            
            # Extract numeric columns
            numeric_data = df.select_dtypes(include=[np.number])
            
            if numeric_data.empty:
                raise ValueError("No numeric data found in CSV file")
            
            # Flatten all numeric values
            data = numeric_data.values.flatten()
            data = data[~np.isnan(data)]  # Remove NaN values
            
            if len(data) == 0:
                raise ValueError("No valid numeric data found")
            
            # Calculate summary statistics
            summary = {
                "mean": float(np.mean(data)),
                "median": float(np.median(data)),
                "variance": float(np.var(data)),
                "stdDev": float(np.std(data))
            }
            
            # Generate plots
            plots = {
                "boxPlotData": self.generate_box_plot(data),
                "histogramData": self.generate_histogram(data)
            }
            
            return {
                "summary": summary,
                "plots": plots
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing CSV: {e}")
            raise
    
    def generate_histogram(self, data: np.ndarray, bins: int = 8) -> List[Dict]:
        """
        Generate histogram data.
        
        Args:
            data: Numeric array
            bins: Number of bins
            
        Returns:
            List of histogram bins with counts
        """
        min_val = float(np.min(data))
        max_val = float(np.max(data))
        
        # Create bins
        bin_edges = np.linspace(min_val, max_val, bins + 1)
        counts, _ = np.histogram(data, bins=bin_edges)
        
        histogram_data = []
        for i in range(bins):
            bin_start = bin_edges[i]
            bin_end = bin_edges[i + 1]
            histogram_data.append({
                "bin": f"{bin_start:.1f}-{bin_end:.1f}",
                "count": int(counts[i])
            })
        
        return histogram_data
    
    def generate_box_plot(self, data: np.ndarray) -> List[Dict]:
        """
        Generate box plot data (quartiles).
        
        Args:
            data: Numeric array
            
        Returns:
            List with box plot data
        """
        q1 = float(np.percentile(data, 25))
        q2 = float(np.percentile(data, 50))  # median
        q3 = float(np.percentile(data, 75))
        min_val = float(np.min(data))
        max_val = float(np.max(data))
        
        return [{
            "x": "Dataset",
            "min": min_val,
            "q1": q1,
            "median": q2,
            "q3": q3,
            "max": max_val
        }]

