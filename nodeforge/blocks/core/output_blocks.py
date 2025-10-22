# nodeforge/blocks/core/output_blocks.py

from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton, QLabel, QHBoxLayout
from PyQt6.QtCore import Qt
import numpy as np

from nodeforge.core.block_base import BlockItemBase


class DisplayBlock(BlockItemBase):
    """
    A terminal block that displays its single input value as text.
    It does not have any outputs.
    """
    BLOCK_NAME = "Display"
    Text = "?"

    def __init__(self, pos):
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs=1,
            num_outputs=0,
            color=QColor("#34495e"),  # A dark, slate color for terminal blocks
        )

    def update_text(self, value_str="?"):
        """Helper method to update the block's display text."""
        self.text_item.setPlainText(f"Output: {value_str}")

    def execute(self, input_values):
        """Takes its input and updates its visual text."""
        result = input_values[0]

        if result is None:
            self.update_text("N/A")  # Not Available / Not Connected
        elif isinstance(result, float):
            self.update_text(f"{result:.2f}")
        else:
            self.update_text(str(result))

        # This block is a terminal node, so it returns an empty list
        return []


class SmartOutputDialog(QDialog):
    """
    A dialog that displays any type of data in an intelligent, formatted way.
    """
    
    def __init__(self, parent=None, data=None, title="Smart Output"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(700, 500)
        
        self.data = data
        self._setup_ui()
        self._display_data()
    
    def _setup_ui(self):
        """Sets up the dialog UI."""
        layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel("📊 Smart Output Viewer")
        title_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Data type info
        self.type_label = QLabel()
        self.type_label.setFont(QFont("Arial", 10))
        self.type_label.setStyleSheet("color: #666; padding: 5px;")
        layout.addWidget(self.type_label)
        
        # Output text area
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setFont(QFont("Courier New", 9))
        layout.addWidget(self.output_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        copy_button = QPushButton("📋 Copy to Clipboard")
        copy_button.clicked.connect(self._copy_to_clipboard)
        button_layout.addWidget(copy_button)
        
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)
        
        layout.addLayout(button_layout)
    
    def _display_data(self):
        """Intelligently formats and displays the data."""
        if self.data is None:
            self.type_label.setText("Type: None")
            self.output_text.setPlainText("No data (None)")
            return
        
        data_type = type(self.data).__name__
        output_lines = []
        
        try:
            # Check if pandas is available and data is DataFrame
            try:
                import pandas as pd
                if isinstance(self.data, pd.DataFrame):
                    self._display_dataframe(self.data)
                    return
                elif isinstance(self.data, pd.Series):
                    self._display_series(self.data)
                    return
            except ImportError:
                pass
            
            # NumPy array
            if isinstance(self.data, np.ndarray):
                self._display_numpy_array(self.data)
                return
            
            # List
            elif isinstance(self.data, list):
                self.type_label.setText(f"Type: List | Length: {len(self.data)}")
                if len(self.data) <= 100:
                    for i, item in enumerate(self.data):
                        output_lines.append(f"[{i}] {item}")
                else:
                    # Show first 50 and last 50
                    for i in range(50):
                        output_lines.append(f"[{i}] {self.data[i]}")
                    output_lines.append(f"\n... ({len(self.data) - 100} items omitted) ...\n")
                    for i in range(len(self.data) - 50, len(self.data)):
                        output_lines.append(f"[{i}] {self.data[i]}")
            
            # Dictionary
            elif isinstance(self.data, dict):
                self.type_label.setText(f"Type: Dictionary | Keys: {len(self.data)}")
                for key, value in self.data.items():
                    # Format value for display
                    if isinstance(value, (list, dict, tuple)) and len(str(value)) > 100:
                        value_str = str(value)[:100] + "..."
                    else:
                        value_str = str(value)
                    output_lines.append(f"{key}: {value_str}")
            
            # Tuple
            elif isinstance(self.data, tuple):
                self.type_label.setText(f"Type: Tuple | Length: {len(self.data)}")
                for i, item in enumerate(self.data):
                    output_lines.append(f"({i}) {item}")
            
            # String
            elif isinstance(self.data, str):
                self.type_label.setText(f"Type: String | Length: {len(self.data)}")
                output_lines.append(self.data)
            
            # Numeric
            elif isinstance(self.data, (int, float)):
                self.type_label.setText(f"Type: {data_type}")
                output_lines.append(f"Value: {self.data}")
                if isinstance(self.data, float):
                    output_lines.append(f"Scientific: {self.data:.6e}")
            
            # Boolean
            elif isinstance(self.data, bool):
                self.type_label.setText(f"Type: Boolean")
                output_lines.append(f"Value: {self.data}")
            
            # Other types
            else:
                self.type_label.setText(f"Type: {data_type}")
                output_lines.append(str(self.data))
            
            self.output_text.setPlainText("\n".join(output_lines))
            
        except Exception as e:
            self.type_label.setText(f"Type: {data_type} (Error formatting)")
            self.output_text.setPlainText(f"Error displaying data:\n{str(e)}\n\nRaw output:\n{str(self.data)}")
    
    def _display_dataframe(self, df):
        """Special formatting for pandas DataFrame."""
        import pandas as pd
        
        rows, cols = df.shape
        self.type_label.setText(f"Type: DataFrame | Shape: {rows} rows × {cols} columns")
        
        output_lines = []
        output_lines.append(f"Columns: {', '.join(df.columns)}\n")
        output_lines.append("=" * 80)
        
        # Show DataFrame info
        output_lines.append(f"\nDataFrame Info:")
        output_lines.append(f"  Rows: {rows}")
        output_lines.append(f"  Columns: {cols}")
        output_lines.append(f"  Memory: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")
        output_lines.append(f"\nColumn Types:")
        for col, dtype in df.dtypes.items():
            output_lines.append(f"  {col}: {dtype}")
        
        output_lines.append("\n" + "=" * 80)
        output_lines.append("\nData Preview (first 20 rows):")
        output_lines.append("=" * 80 + "\n")
        
        # Convert to string with proper formatting
        output_lines.append(df.head(20).to_string())
        
        if rows > 20:
            output_lines.append(f"\n... ({rows - 20} more rows)")
        
        # Statistics for numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            output_lines.append("\n" + "=" * 80)
            output_lines.append("\nStatistics (numeric columns):")
            output_lines.append("=" * 80 + "\n")
            output_lines.append(df[numeric_cols].describe().to_string())
        
        self.output_text.setPlainText("\n".join(output_lines))
    
    def _display_series(self, series):
        """Special formatting for pandas Series."""
        self.type_label.setText(f"Type: Series | Length: {len(series)} | Name: {series.name}")
        
        output_lines = []
        output_lines.append(f"Series: {series.name}")
        output_lines.append(f"Dtype: {series.dtype}")
        output_lines.append("=" * 80 + "\n")
        
        # Show values
        if len(series) <= 100:
            output_lines.append(series.to_string())
        else:
            output_lines.append(series.head(50).to_string())
            output_lines.append(f"\n... ({len(series) - 100} items omitted) ...\n")
            output_lines.append(series.tail(50).to_string())
        
        # Statistics if numeric
        if np.issubdtype(series.dtype, np.number):
            output_lines.append("\n" + "=" * 80)
            output_lines.append("\nStatistics:")
            output_lines.append("=" * 80)
            output_lines.append(series.describe().to_string())
        
        self.output_text.setPlainText("\n".join(output_lines))
    
    def _display_numpy_array(self, arr):
        """Special formatting for NumPy arrays."""
        self.type_label.setText(f"Type: NumPy Array | Shape: {arr.shape} | Dtype: {arr.dtype}")
        
        output_lines = []
        output_lines.append(f"Shape: {arr.shape}")
        output_lines.append(f"Dtype: {arr.dtype}")
        output_lines.append(f"Size: {arr.size} elements")
        output_lines.append(f"Dimensions: {arr.ndim}")
        output_lines.append("=" * 80 + "\n")
        
        # Display array
        with np.printoptions(threshold=1000, edgeitems=10, linewidth=100):
            output_lines.append(str(arr))
        
        # Statistics if numeric
        if np.issubdtype(arr.dtype, np.number):
            output_lines.append("\n" + "=" * 80)
            output_lines.append("\nStatistics:")
            output_lines.append("=" * 80)
            output_lines.append(f"  Min: {np.min(arr)}")
            output_lines.append(f"  Max: {np.max(arr)}")
            output_lines.append(f"  Mean: {np.mean(arr):.6f}")
            output_lines.append(f"  Std Dev: {np.std(arr):.6f}")
            output_lines.append(f"  Sum: {np.sum(arr)}")
        
        self.output_text.setPlainText("\n".join(output_lines))
    
    def _copy_to_clipboard(self):
        """Copies the output text to clipboard."""
        from PyQt6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(self.output_text.toPlainText())
        
        # Show confirmation
        self.type_label.setText(self.type_label.text() + " | ✓ Copied to clipboard!")


class SmartOutputBlock(BlockItemBase):
    """
    A smart terminal block that can display any type of data intelligently.
    Adapts its display format based on the data type.
    """
    BLOCK_NAME = "Smart Output"

    def __init__(self, pos):
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs=1,
            num_outputs=0,  # Terminal block
            color=QColor("#16a085")  # Teal for smart blocks
        )
        
        self.last_data = None
        self.data_summary = "No data"

    def update_text(self):
        """Updates the block's display text."""
        display_name = self.block_label if self.block_label and self.block_label != self.BLOCK_NAME else "Smart Out"
        
        self.text_item.setPlainText(f"{display_name}\n{self.data_summary}")
        self.update_text_position()

    def execute(self, input_values):
        """Receives data and generates a summary."""
        self.last_data = input_values[0] if input_values else None
        
        if self.last_data is None:
            self.data_summary = "None"
            print("SmartOutputBlock: No data")
        else:
            # Generate summary based on type
            try:
                import pandas as pd
                if isinstance(self.last_data, pd.DataFrame):
                    rows, cols = self.last_data.shape
                    self.data_summary = f"DF {rows}×{cols}"
                elif isinstance(self.last_data, pd.Series):
                    self.data_summary = f"Series[{len(self.last_data)}]"
                elif isinstance(self.last_data, np.ndarray):
                    self.data_summary = f"Array{self.last_data.shape}"
                elif isinstance(self.last_data, list):
                    self.data_summary = f"List[{len(self.last_data)}]"
                elif isinstance(self.last_data, dict):
                    self.data_summary = f"Dict[{len(self.last_data)}]"
                elif isinstance(self.last_data, str):
                    preview = self.last_data[:10] + ("..." if len(self.last_data) > 10 else "")
                    self.data_summary = f"'{preview}'"
                elif isinstance(self.last_data, (int, float)):
                    self.data_summary = f"{self.last_data}"
                else:
                    self.data_summary = type(self.last_data).__name__
            except:
                self.data_summary = type(self.last_data).__name__
            
            print(f"SmartOutputBlock: Received {self.data_summary}")
        
        self.update_text()
        return []
    
    def mouseDoubleClickEvent(self, event):
        """Opens a detailed view dialog when double-clicked."""
        parent_widget = None
        if self.scene() and self.scene().views():
            parent_widget = self.scene().views()[0]
        
        dialog = SmartOutputDialog(
            parent=parent_widget,
            data=self.last_data,
            title=f"{self.block_label} - Data Viewer" if self.block_label else "Smart Output - Data Viewer"
        )
        dialog.exec()