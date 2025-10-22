# nodeforge/blocks/core/data_processing_blocks.py

import numpy as np
import pandas as pd
from PyQt6.QtWidgets import QDialog, QMessageBox
from PyQt6.QtGui import QColor

from nodeforge.core.block_base import BlockItemBase


class CSVReaderBlock(BlockItemBase):
    """
    Reads a CSV file and outputs a pandas DataFrame.
    Can also output as numpy array.
    """
    BLOCK_NAME = "Read CSV"
    
    # Define labels for inputs and outputs
    INPUT_LABELS = ["path"]
    OUTPUT_LABELS = ["DataFrame", "array"]

    def __init__(self, pos):
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs=1,  # Input: file path
            num_outputs=2,  # Output 1: DataFrame, Output 2: numpy array
            color=QColor("#3498db")  # Blue for data processing
        )

        self.last_dataframe = None
        self.last_array = None
        self.update_text()

    def update_text(self):
        """Updates the block's display text."""
        display_name = self.block_label if self.block_label and self.block_label != self.BLOCK_NAME else "Read CSV"
        
        if self.last_dataframe is not None:
            rows, cols = self.last_dataframe.shape
            self.text_item.setPlainText(f"{display_name}\n({rows}×{cols})")
        else:
            self.text_item.setPlainText(f"{display_name}\n📊 CSV")
        
        self.update_text_position()

    def execute(self, input_values):
        """Reads the CSV file and returns DataFrame and numpy array."""
        file_path = input_values[0] if input_values and input_values[0] else None
        
        if not file_path:
            print("CSVReaderBlock: No file path provided")
            self.last_dataframe = None
            self.last_array = None
            return [None, None]
        
        try:
            # Read CSV file
            print(f"Reading CSV file: {file_path}")
            df = pd.read_csv(file_path)
            
            # Convert to numpy array
            array = df.to_numpy()
            
            self.last_dataframe = df
            self.last_array = array
            
            print(f"✓ CSV loaded: {df.shape[0]} rows, {df.shape[1]} columns")
            print(f"  Columns: {list(df.columns)}")
            
            self.update_text()
            
            # Return both DataFrame and numpy array
            return [df, array]
            
        except Exception as e:
            print(f"Error reading CSV: {e}")
            self.last_dataframe = None
            self.last_array = None
            return [None, None]


class DataInfoBlock(BlockItemBase):
    """
    Shows information about any data structure.
    Works with DataFrames, arrays, lists, dicts, etc.
    """
    BLOCK_NAME = "Data Info"
    
    # Define labels
    INPUT_LABELS = ["data"]
    OUTPUT_LABELS = ["data"]  # Pass-through

    def __init__(self, pos):
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs=1,  # Accepts any data
            num_outputs=1,  # Passes through the data
            color=QColor("#9b59b6")  # Purple for info blocks
        )

        self.info_text = "No data"
        self.update_text()

    def update_text(self):
        """Updates the block's display text."""
        display_name = self.block_label if self.block_label and self.block_label != self.BLOCK_NAME else "Data Info"
        
        # Show abbreviated info
        if len(self.info_text) > 20:
            info = self.info_text[:17] + "..."
        else:
            info = self.info_text
        
        self.text_item.setPlainText(f"{display_name}\nℹ️ {info}")
        self.update_text_position()

    def execute(self, input_values):
        """Analyzes the input data and displays info."""
        data = input_values[0] if input_values else None
        
        if data is None:
            self.info_text = "None"
            print("DataInfoBlock: No data")
            self.update_text()
            return [data]
        
        # Analyze data
        info_lines = []
        info_lines.append(f"Type: {type(data).__name__}")
        
        try:
            # Pandas DataFrame
            if isinstance(data, pd.DataFrame):
                rows, cols = data.shape
                info_lines.append(f"Shape: {rows} rows × {cols} columns")
                info_lines.append(f"Columns: {', '.join(data.columns[:3])}" + 
                                ("..." if len(data.columns) > 3 else ""))
                info_lines.append(f"Memory: {data.memory_usage(deep=True).sum() / 1024:.1f} KB")
                self.info_text = f"{rows}×{cols} DF"
                
            # NumPy array
            elif isinstance(data, np.ndarray):
                info_lines.append(f"Shape: {data.shape}")
                info_lines.append(f"Dtype: {data.dtype}")
                info_lines.append(f"Size: {data.size} elements")
                self.info_text = f"{data.shape} array"
                
            # List
            elif isinstance(data, list):
                info_lines.append(f"Length: {len(data)}")
                if len(data) > 0:
                    info_lines.append(f"First element type: {type(data[0]).__name__}")
                self.info_text = f"List[{len(data)}]"
                
            # Dictionary
            elif isinstance(data, dict):
                info_lines.append(f"Keys: {len(data)}")
                keys = list(data.keys())[:3]
                info_lines.append(f"Sample keys: {', '.join(map(str, keys))}" + 
                                ("..." if len(data) > 3 else ""))
                self.info_text = f"Dict[{len(data)}]"
                
            # String
            elif isinstance(data, str):
                info_lines.append(f"Length: {len(data)}")
                preview = data[:50] + ("..." if len(data) > 50 else "")
                info_lines.append(f"Preview: {preview}")
                self.info_text = f"str[{len(data)}]"
                
            # Numeric
            elif isinstance(data, (int, float)):
                info_lines.append(f"Value: {data}")
                self.info_text = str(data)
                
            # Boolean
            elif isinstance(data, bool):
                info_lines.append(f"Value: {data}")
                self.info_text = str(data)
                
            # Tuple
            elif isinstance(data, tuple):
                info_lines.append(f"Length: {len(data)}")
                self.info_text = f"Tuple[{len(data)}]"
                
            else:
                info_lines.append(f"Custom type: {type(data).__name__}")
                self.info_text = type(data).__name__
                
        except Exception as e:
            info_lines.append(f"Error analyzing data: {e}")
            self.info_text = "Error"
        
        # Print full info
        print(f"\n=== Data Info ===")
        for line in info_lines:
            print(f"  {line}")
        print("=================\n")
        
        self.update_text()
        
        # Pass through the data
        return [data]


class DataFrameColumnBlock(BlockItemBase):
    """
    Extracts a column from a DataFrame by name or index.
    """
    BLOCK_NAME = "Get Column"
    
    # Define labels
    INPUT_LABELS = ["DataFrame", "column"]
    OUTPUT_LABELS = ["values"]

    def __init__(self, pos):
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs=2,  # Input 1: DataFrame, Input 2: column name/index
            num_outputs=1,  # Output: column data (Series or array)
            color=QColor("#e74c3c")  # Red for extraction
        )

        self.column_name = None
        self.update_text()

    def update_text(self):
        """Updates the block's display text."""
        display_name = self.block_label if self.block_label and self.block_label != self.BLOCK_NAME else "Get Column"
        
        if self.column_name:
            col_str = str(self.column_name)[:10]
            self.text_item.setPlainText(f"{display_name}\n📋 {col_str}")
        else:
            self.text_item.setPlainText(f"{display_name}\n📋 Column")
        
        self.update_text_position()

    def execute(self, input_values):
        """Extracts a column from the DataFrame."""
        df = input_values[0] if input_values and len(input_values) > 0 else None
        column_ref = input_values[1] if input_values and len(input_values) > 1 else None
        
        if df is None:
            print("GetColumnBlock: No DataFrame provided")
            return [None]
        
        if not isinstance(df, pd.DataFrame):
            print(f"GetColumnBlock: Input is not a DataFrame, it's {type(df).__name__}")
            return [None]
        
        if column_ref is None:
            print("GetColumnBlock: No column name/index provided")
            return [None]
        
        try:
            # Try as column name
            if isinstance(column_ref, str):
                if column_ref in df.columns:
                    result = df[column_ref].to_numpy()
                    self.column_name = column_ref
                    print(f"✓ Extracted column '{column_ref}': {len(result)} values")
                    self.update_text()
                    return [result]
            
            # Try as column index
            if isinstance(column_ref, int):
                if 0 <= column_ref < len(df.columns):
                    col_name = df.columns[column_ref]
                    result = df[col_name].to_numpy()
                    self.column_name = col_name
                    print(f"✓ Extracted column {column_ref} ('{col_name}'): {len(result)} values")
                    self.update_text()
                    return [result]
            
            print(f"GetColumnBlock: Column '{column_ref}' not found in DataFrame")
            return [None]
            
        except Exception as e:
            print(f"Error extracting column: {e}")
            return [None]
