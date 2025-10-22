# nodeforge/blocks/core/custom_input_block.py

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
    QLineEdit, QTextEdit, QPushButton, QDialogButtonBox, QCheckBox,
    QSpinBox, QDoubleSpinBox, QGroupBox, QFormLayout
)
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtCore import Qt
import json
import ast

from nodeforge.core.block_base import BlockItemBase


class CustomInputDialog(QDialog):
    """
    A dialog for configuring the custom input block's data type and value.
    """
    
    def __init__(self, parent=None, current_datatype="String", current_value="", current_label="Input"):
        super().__init__(parent)
        self.setWindowTitle("Custom Input Block Settings")
        self.setMinimumWidth(500)
        
        self.current_datatype = current_datatype
        self.current_value = current_value
        
        self._setup_ui(current_label)
        self._load_current_value()
        
    def _setup_ui(self, current_label):
        """Sets up the dialog UI."""
        layout = QVBoxLayout(self)
        
        # Block Label
        label_group = QGroupBox("Block Label")
        label_layout = QFormLayout(label_group)
        
        self.label_input = QLineEdit(current_label)
        self.label_input.setPlaceholderText("e.g., 'My Input', 'Config Value'")
        label_layout.addRow("Label:", self.label_input)
        
        layout.addWidget(label_group)
        
        # Data Type Selection
        datatype_group = QGroupBox("Data Type")
        datatype_layout = QVBoxLayout(datatype_group)
        
        self.datatype_combo = QComboBox()
        self.datatype_combo.addItems([
            "String",
            "Integer",
            "Float",
            "Boolean",
            "List",
            "Dictionary",
            "Tuple",
            "None"
        ])
        self.datatype_combo.setCurrentText(self.current_datatype)
        self.datatype_combo.currentTextChanged.connect(self._on_datatype_changed)
        
        datatype_layout.addWidget(QLabel("Select data type:"))
        datatype_layout.addWidget(self.datatype_combo)
        
        layout.addWidget(datatype_group)
        
        # Value Input Section
        value_group = QGroupBox("Value")
        self.value_layout = QVBoxLayout(value_group)
        
        # Create different input widgets for different data types
        self._create_value_inputs()
        
        layout.addWidget(value_group)
        
        # Help text
        self.help_label = QLabel()
        self.help_label.setStyleSheet("color: #666; font-style: italic;")
        self.help_label.setWordWrap(True)
        layout.addWidget(self.help_label)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        # Update UI for current datatype
        self._on_datatype_changed(self.current_datatype)
        
    def _create_value_inputs(self):
        """Creates input widgets for all data types."""
        
        # String input
        self.string_input = QLineEdit()
        self.string_input.setPlaceholderText("Enter string value...")
        
        # Integer input
        self.int_input = QSpinBox()
        self.int_input.setRange(-2147483648, 2147483647)
        self.int_input.setValue(0)
        
        # Float input
        self.float_input = QDoubleSpinBox()
        self.float_input.setRange(-1e308, 1e308)
        self.float_input.setDecimals(6)
        self.float_input.setValue(0.0)
        
        # Boolean input
        self.bool_input = QCheckBox("Value is True")
        
        # List input (multiline text)
        self.list_input = QTextEdit()
        self.list_input.setPlaceholderText("Enter list items (one per line) or Python list syntax:\n[1, 2, 3]\n['a', 'b', 'c']")
        self.list_input.setMaximumHeight(150)
        self.list_input.setFont(QFont("Courier New", 10))
        
        # Dictionary input (multiline JSON)
        self.dict_input = QTextEdit()
        self.dict_input.setPlaceholderText('Enter JSON dictionary:\n{"key": "value", "number": 123}')
        self.dict_input.setMaximumHeight(150)
        self.dict_input.setFont(QFont("Courier New", 10))
        
        # Tuple input (multiline text)
        self.tuple_input = QTextEdit()
        self.tuple_input.setPlaceholderText("Enter tuple items (one per line) or Python tuple syntax:\n(1, 2, 3)\n('a', 'b', 'c')")
        self.tuple_input.setMaximumHeight(150)
        self.tuple_input.setFont(QFont("Courier New", 10))
        
        # None input (no input needed)
        self.none_label = QLabel("This will output None/null value")
        self.none_label.setStyleSheet("color: #666; font-style: italic;")
        
    def _on_datatype_changed(self, datatype):
        """Updates the value input widget based on selected data type."""
        # Clear existing widgets
        while self.value_layout.count():
            item = self.value_layout.takeAt(0)
            if item.widget():
                item.widget().setVisible(False)
        
        # Add appropriate widget
        if datatype == "String":
            self.value_layout.addWidget(self.string_input)
            self.string_input.setVisible(True)
            self.help_label.setText("Enter any text value.")
            
        elif datatype == "Integer":
            self.value_layout.addWidget(self.int_input)
            self.int_input.setVisible(True)
            self.help_label.setText("Enter a whole number (no decimals).")
            
        elif datatype == "Float":
            self.value_layout.addWidget(self.float_input)
            self.float_input.setVisible(True)
            self.help_label.setText("Enter a decimal number.")
            
        elif datatype == "Boolean":
            self.value_layout.addWidget(self.bool_input)
            self.bool_input.setVisible(True)
            self.help_label.setText("Check for True, uncheck for False.")
            
        elif datatype == "List":
            self.value_layout.addWidget(self.list_input)
            self.list_input.setVisible(True)
            self.help_label.setText("Enter Python list syntax: [1, 2, 3] or one item per line.")
            
        elif datatype == "Dictionary":
            self.value_layout.addWidget(self.dict_input)
            self.dict_input.setVisible(True)
            self.help_label.setText("Enter valid JSON format: {\"key\": \"value\"}")
            
        elif datatype == "Tuple":
            self.value_layout.addWidget(self.tuple_input)
            self.tuple_input.setVisible(True)
            self.help_label.setText("Enter Python tuple syntax: (1, 2, 3) or one item per line.")
            
        elif datatype == "None":
            self.value_layout.addWidget(self.none_label)
            self.none_label.setVisible(True)
            self.help_label.setText("Outputs Python None value (null).")
    
    def _load_current_value(self):
        """Loads the current value into the appropriate input widget."""
        if self.current_datatype == "String":
            self.string_input.setText(str(self.current_value))
            
        elif self.current_datatype == "Integer":
            try:
                self.int_input.setValue(int(self.current_value))
            except (ValueError, TypeError):
                self.int_input.setValue(0)
                
        elif self.current_datatype == "Float":
            try:
                self.float_input.setValue(float(self.current_value))
            except (ValueError, TypeError):
                self.float_input.setValue(0.0)
                
        elif self.current_datatype == "Boolean":
            self.bool_input.setChecked(bool(self.current_value))
            
        elif self.current_datatype == "List":
            if isinstance(self.current_value, list):
                self.list_input.setPlainText(str(self.current_value))
            else:
                self.list_input.setPlainText(str(self.current_value))
                
        elif self.current_datatype == "Dictionary":
            if isinstance(self.current_value, dict):
                self.dict_input.setPlainText(json.dumps(self.current_value, indent=2))
            else:
                self.dict_input.setPlainText(str(self.current_value))
                
        elif self.current_datatype == "Tuple":
            if isinstance(self.current_value, tuple):
                self.tuple_input.setPlainText(str(self.current_value))
            else:
                self.tuple_input.setPlainText(str(self.current_value))
    
    def get_settings(self):
        """Returns the configured settings as a dictionary."""
        datatype = self.datatype_combo.currentText()
        label = self.label_input.text().strip() or "Input"
        
        # Get value based on data type
        value = None
        error_msg = None
        
        try:
            if datatype == "String":
                value = self.string_input.text()
                
            elif datatype == "Integer":
                value = self.int_input.value()
                
            elif datatype == "Float":
                value = self.float_input.value()
                
            elif datatype == "Boolean":
                value = self.bool_input.isChecked()
                
            elif datatype == "List":
                text = self.list_input.toPlainText().strip()
                if text.startswith('[') and text.endswith(']'):
                    # Try to parse as Python literal
                    value = ast.literal_eval(text)
                else:
                    # Split by lines
                    lines = [line.strip() for line in text.split('\n') if line.strip()]
                    # Try to convert to appropriate types
                    value = []
                    for line in lines:
                        try:
                            value.append(ast.literal_eval(line))
                        except:
                            value.append(line)
                            
            elif datatype == "Dictionary":
                text = self.dict_input.toPlainText().strip()
                value = json.loads(text)
                
            elif datatype == "Tuple":
                text = self.tuple_input.toPlainText().strip()
                if text.startswith('(') and text.endswith(')'):
                    # Try to parse as Python literal
                    value = ast.literal_eval(text)
                else:
                    # Split by lines and convert to tuple
                    lines = [line.strip() for line in text.split('\n') if line.strip()]
                    items = []
                    for line in lines:
                        try:
                            items.append(ast.literal_eval(line))
                        except:
                            items.append(line)
                    value = tuple(items)
                    
            elif datatype == "None":
                value = None
                
        except Exception as e:
            error_msg = f"Invalid {datatype} format: {str(e)}"
        
        return {
            'label': label,
            'datatype': datatype,
            'value': value,
            'error': error_msg
        }


class CustomInputBlock(BlockItemBase):
    """
    A versatile input block that supports multiple data types:
    - String
    - Integer
    - Float
    - Boolean
    - List
    - Dictionary
    - Tuple
    - None
    """
    BLOCK_NAME = "Input"

    def __init__(self, pos):
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs=0,  # No inputs - this is a source block
            num_outputs=1,  # One output
            color=QColor("#16a085")  # Teal color for custom input blocks
        )

        # Initialize with default values
        self.datatype = "String"
        self.value = ""
        
        # Update the display
        self.update_text()

    def serialize(self):
        """Serializes the block's state for saving."""
        base_state = super().serialize()
        base_state['state']['datatype'] = self.datatype
        base_state['state']['value'] = self.value
        return base_state

    def deserialize(self, data):
        """Deserializes the block's state when loading."""
        super().deserialize(data)
        state_data = data.get('state', {})
        self.datatype = state_data.get('datatype', "String")
        self.value = state_data.get('value', "")
        self.update_text()

    def update_text(self):
        """Updates the block's display text."""
        display_name = self.block_label if self.block_label and self.block_label != self.BLOCK_NAME else "Input"
        
        # Show data type and abbreviated value
        value_str = self._get_value_display()
        self.text_item.setPlainText(f"{display_name}\n{self.datatype}: {value_str}")
        self.update_text_position()
    
    def _get_value_display(self):
        """Returns an abbreviated string representation of the value for display."""
        if self.value is None:
            return "None"
        
        value_str = str(self.value)
        
        # Truncate long values
        if len(value_str) > 15:
            return value_str[:12] + "..."
        
        return value_str

    def execute(self, input_values):
        """
        Returns the stored value.
        Since this is an input block, it ignores input_values.
        """
        print(f"CustomInputBlock outputting: {self.datatype} = {self.value}")
        return [self.value]

    def mouseDoubleClickEvent(self, event):
        """Opens the custom input dialog when double-clicked."""
        # Get the scene's view to set the dialog's parent
        parent_widget = None
        if self.scene() and self.scene().views():
            parent_widget = self.scene().views()[0]

        # Open the dialog
        dialog = CustomInputDialog(
            parent=parent_widget,
            current_datatype=self.datatype,
            current_value=self.value,
            current_label=self.block_label
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            settings = dialog.get_settings()
            
            # Check for errors
            if settings['error']:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.critical(
                    parent_widget,
                    "Invalid Input",
                    settings['error']
                )
                return
            
            # Update block properties
            self.block_label = settings['label']
            self.datatype = settings['datatype']
            self.value = settings['value']
            
            # Update the display
            self.update_text()
