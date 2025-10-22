# # nodeforge/blocks/core/processing_blocks.py
#
# from PyQt6.QtWidgets import QInputDialog
# from PyQt6.QtGui import QColor
#
# from nodeforge.core.block_base import BlockItemBase
#
#
# class OperatorBlock(BlockItemBase):
#     """
#     A block that performs a basic arithmetic operation on two inputs.
#     """
#     BLOCK_NAME = "Operator"
#
#     def __init__(self, pos):
#         super().__init__(
#             block_name=self.BLOCK_NAME,
#             pos=pos,
#             num_inputs=2,
#             num_outputs=1,
#             color=QColor("#e67e22")  # An orange color for processing blocks
#         )
#
#         self.operator = "+"
#         self.pos = pos
#         self.num_inputs = 2 # default
#         self.num_outputs = 1 # default
#         self.color = QColor("#e67e22") # default
#         self.update_text()
#
#     def update_text(self):
#         self.text_item.setPlainText(f"Operator: {self.operator}")
#
#     def execute(self, input_values):
#         """Performs the calculation based on the current operator."""
#         # --- Safely get inputs, defaulting to 0 if an input is not connected ---
#         # The `input_values` list will contain `None` for any unconnected socket.
#         a = input_values[0] if input_values[0] is not None else 0
#         b = input_values[1] if input_values[1] is not None else 0
#
#         # Perform the operation
#         op = self.operator
#         if op == "+":
#             result = a + b
#         elif op == "-":
#             result = a - b
#         elif op == "*":
#             result = a * b
#         elif op == "/":
#             # --- Handle division by zero gracefully ---
#             result = a / b if b != 0 else float('inf')
#         else:
#             result = 0.0
#
#         return [result]
#
#     def mouseDoubleClickEvent(self, event):
#         operators = ["+", "-", "*", "/"]
#         new_op, ok = QInputDialog.getItem(
#             None,
#             "Select Operator",
#             "Operation:",
#             operators,
#             current=operators.index(self.operator),
#             editable=False
#         )
#
#         if ok:
#             self.operator = new_op
#             self.update_text()
import numpy as np
# nodeforge/blocks/core/processing_blocks.py

# Remove QInputDialog as we'll use our custom dialog
# from PyQt6.QtWidgets import QInputDialog
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QDialog  # Import QDialog to check dialog return code

from nodeforge.core.block_base import BlockItemBase
from nodeforge.gui.dialogs.block_settings_dialog import OperatorSettingsDialog  # Import the specialized dialog


class OperatorBlock(BlockItemBase):
    """
    A block that performs a basic arithmetic operation on two inputs.
    """
    BLOCK_NAME = "Operator"
    
    # Define meaningful labels for inputs
    INPUT_LABELS = ["a", "b"]  # Default for 2 inputs, will auto-extend if more inputs added
    OUTPUT_LABELS = ["result"]

    def __init__(self, pos,operator="+"):
        # Initialize base class properties.
        # These properties (block_name, num_inputs, num_outputs, color) are now stored
        # as instance attributes in BlockItemBase.
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs=2,  # Default inputs for OperatorBlock
            num_outputs=1,  # Default outputs for OperatorBlock
            color=QColor("#e67e22")  # An orange color for processing blocks
        )
        self.operator = operator
        # Call update_text to initially set the text item based on operator and label.
        self.update_text()

    def update_text(self):
        """
        Overrides BlockItemBase.update_text to include the operator in the displayed text.
        """
        # Get the user-defined label from the base class.
        # Fallback to BLOCK_NAME if the label is empty or still default.
        display_name = self.block_label
        if not display_name or display_name == self.BLOCK_NAME:
            display_name = self.BLOCK_NAME  # Use the class's default type name

        # Set the text of the block's main text item
        self.text_item.setPlainText(f"{display_name}\nOp: {self.operator}")

        # Ensure the text is correctly positioned after updating its content
        self.update_text_position()  # This method is now in BlockItemBase

    def execute(self, input_values):
        """Performs the calculation based on the current operator with flexible input count using NumPy."""

        # Convert input list to NumPy array with type float, replacing None with 0
        arr = np.array([x if x is not None else 0 for x in input_values], dtype=float)

        # Default result
        result = 0.0
        op = self.operator

        if len(arr) == 0:
            return [0.0]

        if op == "+":
            result = np.sum(arr)
        elif op == "-":
            result = arr[0] - np.sum(arr[1:]) if len(arr) > 1 else arr[0]
        elif op == "*":
            result = np.prod(arr)
        elif op == "/":
            # Division is left-associative: (((a / b) / c) / d)...
            result = arr[0]
            for val in arr[1:]:
                result = result / val if val != 0 else float('inf')

        return [result]

    def update_block_ui_and_geometry(self, new_block_label, new_num_inputs, new_num_outputs):
        """
        Override to update input labels when input count changes.
        """
        # Update input labels to match new input count
        if new_num_inputs != self.num_inputs:
            # Generate labels: a, b, c, d, ... or in0, in1, in2 for many inputs
            if new_num_inputs <= 26:
                # Use letters a-z
                self.INPUT_LABELS = [chr(97 + i) for i in range(new_num_inputs)]
            else:
                # Use in0, in1, in2, etc.
                self.INPUT_LABELS = [f"in{i}" for i in range(new_num_inputs)]
        
        # Call parent method
        super().update_block_ui_and_geometry(new_block_label, new_num_inputs, new_num_outputs)

    def mouseDoubleClickEvent(self, event):
        """
        Opens a specialized settings dialog for the OperatorBlock,
        allowing modification of block label, input/output counts, and the operator.
        """
        # Get the scene's view to set the dialog's parent
        parent_widget = None
        if self.scene() and self.scene().views():
            parent_widget = self.scene().views()[0]

        dialog = OperatorSettingsDialog(
            parent=parent_widget,
            block_label=self.block_label,  # Current user-defined label
            num_inputs=self.num_inputs,  # Current number of inputs
            num_outputs=self.num_outputs,  # Current number of outputs
            current_operator=self.operator,  # Current operator
            operators=["+", "-", "*", "/"]  # Available operators
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            settings = dialog.get_settings()

            # Update base class properties and geometry using the inherited method
            # This handles label, input count, output count, and recreates nodes.
            self.update_block_ui_and_geometry(
                settings["block_label"],
                settings["num_inputs"],
                settings["num_outputs"]
            )

            # Update OperatorBlock specific property
            self.operator = settings["operator"]

            # Update the text displayed on the block (which combines label and operator)
            # This call is redundant if update_block_ui_and_geometry calls update_text(),
            # but safer to ensure OperatorBlock's specific text is updated last.
            self.update_text()

            # If the dialog was rejected/closed, no changes are applied.
        # No need to call super().mouseDoubleClickEvent(event) here, as this block
        # is fully handling the double-click behavior with its specialized dialog.