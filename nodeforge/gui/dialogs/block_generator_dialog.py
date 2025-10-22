# nodeforge/gui/dialogs/block_generator_dialog.py
import os

from PyQt6.QtWidgets import QTextEdit, QLabel, QFormLayout
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QDialog, QMessageBox, QLineEdit, QSpinBox, QDialogButtonBox, QVBoxLayout
from PyQt6.QtCore import pyqtSignal


# (You'd also import QFormLayout, QLineEdit, etc. from your standalone tool)

# Assume the generate_block_code function from the standalone tool is here.
def generate_block_code(name, num_inputs, num_outputs):
    """
    Takes block details and generates a complete, commented Python class string.

    Args:
        name (str): The display name for the block (e.g., "My Adder").
        num_inputs (int): The number of input nodes.
        num_outputs (int): The number of output nodes.

    Returns:
        str: The generated Python code as a string.
    """
    class_name = "".join(word.capitalize() for word in name.replace("-", " ").split()) + "Block"

    template = f"""
# ==============================================================================
#  GENERATED BLOCK: {name}
# ==============================================================================
#
#  Instructions:
#
#  1. SAVE THIS CODE:
#     Save this code into a new Python file (e.g., `{class_name.lower()}.py`)
#     inside your project, perhaps in a 'custom_blocks' folder.
#
#  2. CHECK THE IMPORT:
#     Make sure the 'from ... import BlockItemBase' line below points to the
#     correct file and base class in your main project.
#
#  3. FILL IN THE LOGIC:
#     Go to the `execute` method and write your block's logic.
#
# ==============================================================================

# All custom blocks must inherit from your project's base block class.
from nodeforge.core.block_base import BlockItemBase
from PyQt6.QtGui import QColor

class {class_name}(BlockItemBase):
    # The name that will be displayed in the application's sidebar
    BLOCK_NAME = "{name}"

    def __init__(self, pos):
        # Pass the block's definition to the base class constructor.
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs={num_inputs},
            num_outputs={num_outputs},
            color=QColor("#1abc9c") # Give custom blocks a distinct color
        )

        # You can add custom properties for your block here.
        # These properties can be edited via a double-click event or a properties panel.
        # Example:
        # self.my_custom_value = 10.0

    def execute(self, input_values):
        '''
        The core logic of your block. This method is called by the evaluation engine.

        Args:
            input_values (list): A list of values from the connected input nodes.
                                 The order matches the node order (top to bottom).
                                 An unconnected input will be `None`.

        Returns:
            list: A list of values for the output nodes. The length of this
                  list MUST match the number of outputs ({num_outputs}).
        '''
        # This print statement is great for debugging your new block.
        # The {{...}} becomes a literal {...} in the final code.
        print(f"Executing '{name}' with inputs: {{input_values}}")

        # --- YOUR CUSTOM LOGIC GOES HERE ---

        # Example logic: Adds all valid inputs and sends the result to the first output.
        result = 0.0
        try:
            # Filter out None values from unconnected inputs before summing
            valid_inputs = [val for val in input_values if val is not None]
            if valid_inputs:
                result = sum(valid_inputs)
        except TypeError:
            print(f"Warning: Non-numeric input received by '{name}'.")
            # Handle the error gracefully, e.g., by returning a default value.
            result = 0.0

        # -------------------------------------

        # You must return a list with one value for each output node.
        # For example, if you have 2 outputs, you could return: [result, result / 2]
        output_values = [result] * {num_outputs}

        return output_values
"""
    return template.strip()

class BlockGeneratorDialog(QDialog):
    
    # Signal emitted when a block is successfully generated
    # Args: (file_path: str, block_name: str)
    block_generated = pyqtSignal(str, str)
    
    def __init__(self, parent):

        super().__init__(parent)
        dialog = QDialog()
        dialog.setWindowTitle("Block Definition")

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g., 'Power', 'String Formatter'")
        self.inputs_spin = QSpinBox()
        self.inputs_spin.setRange(0, 16);
        self.inputs_spin.setValue(2)
        self.outputs_spin = QSpinBox()
        self.outputs_spin.setRange(0, 16);
        self.outputs_spin.setValue(1)

        form_layout = QFormLayout(dialog)
        form_layout.addRow("Block Display Name:", self.name_input)
        form_layout.addRow("Number of Inputs:", self.inputs_spin)
        form_layout.addRow("Number of Outputs:", self.outputs_spin)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form_layout.addWidget(buttons)

        # Step 2: Show the dialog and wait for the user to click OK or Cancel.
        if not dialog.exec():
            print("Block creation cancelled.")
            return

        # Step 3: If user clicked OK, retrieve the data.
        block_name = self.name_input.text().strip()
        num_inputs = self.inputs_spin.value()
        num_outputs = self.outputs_spin.value()

        # Step 4: Validate the input.
        if not block_name:
            QMessageBox.critical(None, "Error", "Block name cannot be empty.")
            return

        # Step 5: Generate the code string.
        generated_code = generate_block_code(block_name, num_inputs, num_outputs)

        # Step 6: Show the generated code in a new, dedicated window.
        self.show_code_display_window(block_name, generated_code)

    def accept(self):
        """Overrides the default accept to save the file."""
        # Retrieve data from form widgets
        block_name = self.name_input.text().strip()
        num_inputs = self.inputs_spin.value()
        num_outputs = self.outputs_spin.value()

        if not block_name:
            QMessageBox.critical(self, "Error", "Block name cannot be empty.")
            return

        # Define the path where user blocks are stored
        plugin_path = "plugins/blocks"
        os.makedirs(plugin_path, exist_ok=True)  # Ensure the directory exists

        # Sanitize name for the filename
        sanitized_name = block_name.lower().replace(" ", "_").replace("-", "_")
        file_path = os.path.join(plugin_path, f"{sanitized_name}_block.py")

        if os.path.exists(file_path):
            QMessageBox.warning(self, "File Exists",
                                f"A file already exists at:\n{file_path}\nPlease choose a different name.")
            return

        # Generate the code
        code_content = generate_block_code(block_name, num_inputs, num_outputs)  # Using the same function

        # Write the code to the file
        try:
            with open(file_path, "w") as f:
                f.write(code_content)

            # Emit signal to notify that block was generated
            self.block_generated.emit(file_path, block_name)
            
            super().accept()  # Close the dialog

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not write file: {e}")

    def show_code_display_window(self, block_name, code):
        """Creates and shows a window to display the final code."""
        display_dialog = QDialog()
        display_dialog.setWindowTitle(f"Generated Code for '{block_name}'")
        display_dialog.setMinimumSize(750, 650)

        info_label = QLabel(
            "<b>Success!</b> Copy the code below and save it as a <b>.py</b> file in your project."
        )
        info_label.setWordWrap(True)

        code_edit = QTextEdit()
        code_edit.setPlainText(code)
        code_edit.setReadOnly(True)
        code_edit.setFont(QFont("Courier New", 11))

        layout = QVBoxLayout(display_dialog)
        layout.addWidget(info_label)
        layout.addWidget(code_edit)

        display_dialog.exec()