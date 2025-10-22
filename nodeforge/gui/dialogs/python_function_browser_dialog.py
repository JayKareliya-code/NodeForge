# nodeforge/gui/dialogs/python_function_browser_dialog.py
import os
import inspect
import builtins
import importlib
from typing import Any, Callable

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLineEdit, QListWidget, 
    QListWidgetItem, QPushButton, QLabel, QTextEdit, QMessageBox,
    QSplitter, QGroupBox, QSpinBox, QFormLayout, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class PythonFunctionBrowserDialog(QDialog):
    """
    A dialog that allows users to browse and search Python built-in functions
    and standard library functions, then generate NodeForge blocks for them.
    """
    
    # Signal emitted when a block is successfully generated
    # Args: (file_path: str, block_name: str)
    block_generated = pyqtSignal(str, str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Python Function Browser - Generate Blocks")
        self.setMinimumSize(1000, 700)
        
        # Store discovered functions
        self.functions_catalog = {}
        
        # Setup UI
        self._setup_ui()
        
        # Populate with Python functions
        self._discover_python_functions()
        
    def _setup_ui(self):
        """Creates the dialog layout and widgets."""
        main_layout = QVBoxLayout(self)
        
        # Title
        title_label = QLabel("🐍 Python Function Browser")
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # Search bar
        search_layout = QHBoxLayout()
        search_label = QLabel("Search:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Type to filter functions (e.g., 'math', 'abs', 'string')...")
        self.search_input.textChanged.connect(self._filter_functions)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        main_layout.addLayout(search_layout)
        
        # Splitter for function list and details
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left side - Function list
        list_group = QGroupBox("Available Functions")
        list_layout = QVBoxLayout(list_group)
        
        self.function_list = QListWidget()
        self.function_list.itemSelectionChanged.connect(self._on_function_selected)
        self.function_list.itemDoubleClicked.connect(self._on_generate_clicked)
        list_layout.addWidget(self.function_list)
        
        list_info = QLabel(f"Double-click to generate block")
        list_info.setStyleSheet("color: #666; font-style: italic;")
        list_layout.addWidget(list_info)
        
        splitter.addWidget(list_group)
        
        # Right side - Function details and generation options
        details_group = QGroupBox("Function Details & Generation Options")
        details_layout = QVBoxLayout(details_group)
        
        # Function signature and docstring
        self.function_info = QTextEdit()
        self.function_info.setReadOnly(True)
        self.function_info.setFont(QFont("Courier New", 10))
        self.function_info.setMaximumHeight(250)
        details_layout.addWidget(QLabel("Function Information:"))
        details_layout.addWidget(self.function_info)
        
        # Generation options
        options_form = QFormLayout()
        
        self.custom_name_input = QLineEdit()
        self.custom_name_input.setPlaceholderText("Leave empty to use function name")
        options_form.addRow("Custom Block Name:", self.custom_name_input)
        
        self.num_inputs_spin = QSpinBox()
        self.num_inputs_spin.setRange(0, 16)
        self.num_inputs_spin.setValue(2)
        options_form.addRow("Number of Inputs:", self.num_inputs_spin)
        
        self.num_outputs_spin = QSpinBox()
        self.num_outputs_spin.setRange(1, 16)
        self.num_outputs_spin.setValue(1)
        options_form.addRow("Number of Outputs:", self.num_outputs_spin)
        
        self.error_handling_check = QCheckBox("Include error handling")
        self.error_handling_check.setChecked(True)
        options_form.addRow("", self.error_handling_check)
        
        details_layout.addLayout(options_form)
        
        # Code preview
        details_layout.addWidget(QLabel("Generated Code Preview:"))
        self.code_preview = QTextEdit()
        self.code_preview.setReadOnly(True)
        self.code_preview.setFont(QFont("Courier New", 9))
        details_layout.addWidget(self.code_preview)
        
        splitter.addWidget(details_group)
        splitter.setSizes([300, 700])
        
        main_layout.addWidget(splitter)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.preview_button = QPushButton("Preview Code")
        self.preview_button.clicked.connect(self._on_preview_clicked)
        self.preview_button.setEnabled(False)
        button_layout.addWidget(self.preview_button)
        
        self.generate_button = QPushButton("Generate & Save Block")
        self.generate_button.clicked.connect(self._on_generate_clicked)
        self.generate_button.setEnabled(False)
        self.generate_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        button_layout.addWidget(self.generate_button)
        
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.reject)
        button_layout.addWidget(close_button)
        
        main_layout.addLayout(button_layout)
    
    def _discover_python_functions(self):
        """Discovers Python built-in functions and common standard library functions."""
        self.functions_catalog = {}
        
        # Built-in functions
        for name in dir(builtins):
            obj = getattr(builtins, name)
            if callable(obj) and not name.startswith('_'):
                self.functions_catalog[f"builtins.{name}"] = {
                    'module': 'builtins',
                    'name': name,
                    'function': obj,
                    'category': 'Built-in'
                }
        
        # Common standard library modules
        stdlib_modules = [
            'math', 'random', 'statistics', 'datetime', 'time',
            'json', 'csv', 're', 'os.path', 'itertools', 'functools',
            'collections', 'string', 'decimal', 'fractions'
        ]
        
        for module_name in stdlib_modules:
            try:
                module = importlib.import_module(module_name)
                for name in dir(module):
                    obj = getattr(module, name)
                    if callable(obj) and not name.startswith('_'):
                        key = f"{module_name}.{name}"
                        self.functions_catalog[key] = {
                            'module': module_name,
                            'name': name,
                            'function': obj,
                            'category': f'Module: {module_name}'
                        }
            except ImportError:
                continue
        
        # Populate the list
        self._populate_function_list()
    
    def _populate_function_list(self):
        """Populates the function list widget."""
        self.function_list.clear()
        for key in sorted(self.functions_catalog.keys()):
            item = QListWidgetItem(key)
            self.function_list.addItem(item)
    
    def _filter_functions(self, search_text):
        """Filters the function list based on search text."""
        search_text = search_text.lower()
        
        for i in range(self.function_list.count()):
            item = self.function_list.item(i)
            if search_text in item.text().lower():
                item.setHidden(False)
            else:
                item.setHidden(True)
    
    def _on_function_selected(self):
        """Called when a function is selected from the list."""
        selected_items = self.function_list.selectedItems()
        if not selected_items:
            self.generate_button.setEnabled(False)
            self.preview_button.setEnabled(False)
            self.function_info.clear()
            self.code_preview.clear()
            return
        
        self.generate_button.setEnabled(True)
        self.preview_button.setEnabled(True)
        
        # Get function details
        func_key = selected_items[0].text()
        func_data = self.functions_catalog[func_key]
        
        # Display function information
        self._display_function_info(func_data)
        
        # Auto-detect number of parameters
        try:
            sig = inspect.signature(func_data['function'])
            num_params = len([p for p in sig.parameters.values() 
                            if p.default == inspect.Parameter.empty and 
                            p.kind not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)])
            self.num_inputs_spin.setValue(max(1, num_params))
        except (ValueError, TypeError):
            # Some built-ins don't have signatures
            self.num_inputs_spin.setValue(2)
    
    def _display_function_info(self, func_data):
        """Displays information about the selected function."""
        func = func_data['function']
        info_text = f"Module: {func_data['module']}\n"
        info_text += f"Function: {func_data['name']}\n"
        info_text += f"Category: {func_data['category']}\n\n"
        
        # Try to get signature
        try:
            sig = inspect.signature(func)
            info_text += f"Signature: {func_data['name']}{sig}\n\n"
        except (ValueError, TypeError):
            info_text += f"Signature: {func_data['name']}(...)\n\n"
        
        # Get docstring
        doc = inspect.getdoc(func)
        if doc:
            # Limit docstring length for display
            doc_lines = doc.split('\n')[:15]
            info_text += "Documentation:\n" + '\n'.join(doc_lines)
            if len(doc.split('\n')) > 15:
                info_text += "\n... (truncated)"
        else:
            info_text += "Documentation: Not available"
        
        self.function_info.setPlainText(info_text)
    
    def _on_preview_clicked(self):
        """Generates and displays a preview of the block code."""
        selected_items = self.function_list.selectedItems()
        if not selected_items:
            return
        
        func_key = selected_items[0].text()
        func_data = self.functions_catalog[func_key]
        
        # Generate code
        code = self._generate_block_code(func_data)
        self.code_preview.setPlainText(code)
    
    def _on_generate_clicked(self):
        """Generates the block file and saves it."""
        selected_items = self.function_list.selectedItems()
        if not selected_items:
            return
        
        func_key = selected_items[0].text()
        func_data = self.functions_catalog[func_key]
        
        # Get custom name or use function name
        block_name = self.custom_name_input.text().strip()
        if not block_name:
            block_name = func_data['name'].title()
        
        # Generate code
        code = self._generate_block_code(func_data)
        
        # Save to file
        plugin_path = "plugins/blocks"
        os.makedirs(plugin_path, exist_ok=True)
        
        # Sanitize filename
        sanitized_name = func_data['name'].lower().replace(" ", "_")
        file_path = os.path.join(plugin_path, f"{sanitized_name}_block.py")
        
        # Check if file exists
        if os.path.exists(file_path):
            reply = QMessageBox.question(
                self,
                "File Exists",
                f"A block file already exists at:\n{file_path}\n\nDo you want to overwrite it?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
        
        # Write file
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(code)
            
            # Emit signal to notify that block was generated
            self.block_generated.emit(file_path, block_name)
            
            # Don't show the restart message anymore - hot reload handles it
            # The main window will show a success message after hot-reloading
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to save block file:\n{str(e)}"
            )
    
    def _generate_block_code(self, func_data):
        """Generates the Python code for a block based on function data."""
        block_name = self.custom_name_input.text().strip()
        if not block_name:
            block_name = func_data['name'].title()
        
        num_inputs = self.num_inputs_spin.value()
        num_outputs = self.num_outputs_spin.value()
        include_error_handling = self.error_handling_check.isChecked()
        
        class_name = "".join(word.capitalize() for word in block_name.replace("-", " ").split()) + "Block"
        
        # Build import statement
        if func_data['module'] == 'builtins':
            import_statement = "# Built-in function - no import needed"
            function_call = func_data['name']
        else:
            import_statement = f"import {func_data['module']}"
            function_call = f"{func_data['module']}.{func_data['name']}"
        
        # Get function documentation
        doc = inspect.getdoc(func_data['function'])
        func_doc = doc.split('\n')[0] if doc else "Python function block"
        
        # Try to get parameter names from function signature
        input_labels = []
        try:
            sig = inspect.signature(func_data['function'])
            params = [p for p in sig.parameters.values() 
                     if p.kind not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)]
            input_labels = [p.name for p in params[:num_inputs]]
        except (ValueError, TypeError):
            pass
        
        # Fill remaining labels with generic names if needed
        while len(input_labels) < num_inputs:
            input_labels.append(f"in{len(input_labels)}")
        
        # Generate input labels code
        if num_inputs > 0:
            input_labels_code = f"    INPUT_LABELS = {input_labels}\n"
        else:
            input_labels_code = ""
        
        # Generate output labels code
        if num_outputs > 1:
            output_labels = [f"out{i}" for i in range(num_outputs)]
            output_labels_code = f"    OUTPUT_LABELS = {output_labels}\n"
        elif num_outputs == 1:
            output_labels_code = "    OUTPUT_LABELS = [\"result\"]\n"
        else:
            output_labels_code = ""
        
        # Generate execute method logic
        if include_error_handling:
            execute_logic = f"""        # Extract and validate inputs
        try:
            # Filter out None values from unconnected inputs
            valid_inputs = [val for val in input_values if val is not None]
            
            if not valid_inputs:
                print(f"Warning: '{block_name}' has no connected inputs.")
                return [None] * {num_outputs}
            
            # Call the Python function
            result = {function_call}(*valid_inputs)
            
            # Handle different output configurations
            if {num_outputs} == 1:
                return [result]
            else:
                # If multiple outputs, you may want to customize this logic
                # For now, we'll return the result in the first output and None for others
                return [result] + [None] * ({num_outputs} - 1)
                
        except Exception as e:
            print(f"Error in '{block_name}' block: {{e}}")
            return [None] * {num_outputs}"""
        else:
            execute_logic = f"""        # Filter out None values from unconnected inputs
        valid_inputs = [val for val in input_values if val is not None]
        
        # Call the Python function
        result = {function_call}(*valid_inputs) if valid_inputs else None
        
        # Return result(s)
        if {num_outputs} == 1:
            return [result]
        else:
            return [result] + [None] * ({num_outputs} - 1)"""
        
        template = f'''# ==============================================================================
#  AUTO-GENERATED PYTHON FUNCTION BLOCK: {block_name}
# ==============================================================================
#  Function: {func_data['module']}.{func_data['name']}
#  Description: {func_doc}
#  Generated by: NodeForge Python Function Browser
# ==============================================================================

{import_statement}
from nodeforge.core.block_base import BlockItemBase
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QInputDialog


class {class_name}(BlockItemBase):
    """
    A block that wraps the Python function: {function_call}
    
    {func_doc}
    """
    BLOCK_NAME = "{block_name}"
    
{input_labels_code}{output_labels_code}
    def __init__(self, pos):
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs={num_inputs},
            num_outputs={num_outputs},
            color=QColor("#9b59b6")  # Purple for Python function blocks
        )
        
        # You can add custom properties here
        # self.custom_param = None

    def execute(self, input_values):
        """
        Executes the {function_call} function with the provided inputs.
        
        Args:
            input_values (list): Input values from connected nodes
            
        Returns:
            list: Output values for connected nodes
        """
        print(f"Executing '{{self.BLOCK_NAME}}' with inputs: {{input_values}}")
        
{execute_logic}

    def update_text(self):
        """Updates the block's display text."""
        display_name = self.block_label if self.block_label else self.BLOCK_NAME
        self.text_item.setPlainText(display_name)
        self.update_text_position()

    # Optional: Add double-click handler for custom settings
    # def mouseDoubleClickEvent(self, event):
    #     """Override to add custom configuration dialog."""
    #     # Add your custom dialog here
    #     super().mouseDoubleClickEvent(event)
'''
        
        return template
