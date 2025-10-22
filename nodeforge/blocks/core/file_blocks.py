# nodeforge/blocks/core/file_blocks.py

import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QDialogButtonBox, QFileDialog, QTextEdit,
    QGroupBox, QFormLayout
)
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtCore import Qt

from nodeforge.core.block_base import BlockItemBase


class FilePathDialog(QDialog):
    """Dialog for selecting or entering a file path."""
    
    def __init__(self, parent=None, current_path="", file_filter="All Files (*)"):
        super().__init__(parent)
        self.setWindowTitle("File Path Configuration")
        self.setMinimumWidth(600)
        
        self.file_filter = file_filter
        
        layout = QVBoxLayout(self)
        
        # File path input
        path_group = QGroupBox("File Path")
        path_layout = QVBoxLayout(path_group)
        
        self.path_input = QLineEdit(current_path)
        self.path_input.setPlaceholderText("Enter file path or browse...")
        
        browse_button = QPushButton("📁 Browse...")
        browse_button.clicked.connect(self._browse_file)
        
        path_layout.addWidget(QLabel("File Path:"))
        path_layout.addWidget(self.path_input)
        path_layout.addWidget(browse_button)
        
        layout.addWidget(path_group)
        
        # File info
        info_group = QGroupBox("File Information")
        info_layout = QVBoxLayout(info_group)
        
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setMaximumHeight(150)
        self.info_text.setFont(QFont("Courier New", 9))
        
        info_layout.addWidget(self.info_text)
        layout.addWidget(info_group)
        
        # Update info when path changes
        self.path_input.textChanged.connect(self._update_file_info)
        self._update_file_info()
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
    
    def _browse_file(self):
        """Opens file browser dialog."""
        current_path = self.path_input.text().strip()
        start_dir = os.path.dirname(current_path) if current_path and os.path.exists(current_path) else ""
        
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select File",
            start_dir,
            self.file_filter
        )
        
        if file_path:
            self.path_input.setText(file_path)
    
    def _update_file_info(self):
        """Updates file information display."""
        path = self.path_input.text().strip()
        
        if not path:
            self.info_text.setPlainText("No file selected")
            return
        
        info = []
        info.append(f"Path: {path}")
        
        if os.path.exists(path):
            info.append(f"Status: ✓ File exists")
            info.append(f"Size: {os.path.getsize(path):,} bytes")
            info.append(f"Extension: {os.path.splitext(path)[1]}")
            
            # Get file name
            info.append(f"Filename: {os.path.basename(path)}")
            info.append(f"Directory: {os.path.dirname(path)}")
        else:
            info.append(f"Status: ✗ File not found")
        
        self.info_text.setPlainText("\n".join(info))
    
    def get_path(self):
        """Returns the selected file path."""
        return self.path_input.text().strip()


class FileBlock(BlockItemBase):
    """
    A block that stores and outputs a file path.
    Can be used as input for file processing blocks.
    """
    BLOCK_NAME = "File"

    def __init__(self, pos):
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs=0,  # No inputs - this is a source block
            num_outputs=1,  # Outputs file path
            color=QColor("#e67e22")  # Orange for file blocks
        )

        self.file_path = ""
        self.file_filter = "All Files (*)"
        self.update_text()

    def serialize(self):
        """Serializes the block's state for saving."""
        base_state = super().serialize()
        base_state['state']['file_path'] = self.file_path
        base_state['state']['file_filter'] = self.file_filter
        return base_state

    def deserialize(self, data):
        """Deserializes the block's state when loading."""
        super().deserialize(data)
        state_data = data.get('state', {})
        self.file_path = state_data.get('file_path', "")
        self.file_filter = state_data.get('file_filter', "All Files (*)")
        self.update_text()

    def update_text(self):
        """Updates the block's display text."""
        display_name = self.block_label if self.block_label and self.block_label != self.BLOCK_NAME else "File"
        
        if self.file_path:
            # Show just the filename
            filename = os.path.basename(self.file_path)
            if len(filename) > 12:
                filename = filename[:9] + "..."
            self.text_item.setPlainText(f"{display_name}\n📄 {filename}")
        else:
            self.text_item.setPlainText(f"{display_name}\n(No file)")
        
        self.update_text_position()

    def execute(self, input_values):
        """Returns the file path."""
        if self.file_path and os.path.exists(self.file_path):
            print(f"FileBlock outputting path: {self.file_path}")
            return [self.file_path]
        else:
            print(f"Warning: File path not set or file doesn't exist: {self.file_path}")
            return [None]

    def mouseDoubleClickEvent(self, event):
        """Opens the file path dialog when double-clicked."""
        parent_widget = None
        if self.scene() and self.scene().views():
            parent_widget = self.scene().views()[0]

        dialog = FilePathDialog(
            parent=parent_widget,
            current_path=self.file_path,
            file_filter=self.file_filter
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.file_path = dialog.get_path()
            self.update_text()


class CSVFileBlock(FileBlock):
    """
    Specialized file block for CSV files.
    Pre-configured with CSV file filter.
    """
    BLOCK_NAME = "CSV File"

    def __init__(self, pos):
        super().__init__(pos)
        self.file_filter = "CSV Files (*.csv);;Text Files (*.txt);;All Files (*)"
        self.setColor(QColor("#27ae60"))  # Green for CSV files
        self.update_text()
    
    def setColor(self, color):
        """Helper to update block color."""
        from PyQt6.QtGui import QBrush
        self.setBrush(QBrush(color))
