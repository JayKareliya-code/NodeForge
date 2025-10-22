# nodeforge/blocks/core/input_blocks.py

from PyQt6.QtWidgets import QInputDialog
from PyQt6.QtGui import QColor

# All blocks MUST inherit from the base class in block_base.py
from nodeforge.core.block_base import BlockItemBase


class NumberBlock(BlockItemBase):
    """
    A simple block that outputs a constant numerical value.
    This block introduces data into the graph.
    """
    # This class variable is used by the registry to identify the block
    BLOCK_NAME = "Number"

    def __init__(self, pos):
        # --- Call the base class constructor with this block's specific details ---
        super().__init__(
            block_name=self.BLOCK_NAME,
            pos=pos,
            num_inputs=0,  # No inputs
            num_outputs=1,  # One output
            color=QColor("#2ecc71")  # A green color for data source blocks
        )

        # --- Custom properties for this specific block ---
        self.value = 0.0

        # Set the initial display text
        self.update_text()

    def update_text(self):
        """A helper method to consistently format and update the block's display text."""
        # Overwrite the block name with its current value for clarity
        self.text_item.setPlainText(f"Value: {self.value:.2f}")

    def execute(self, input_values):
        """
        The core logic for the Number block.
        It ignores `input_values` (since it has none) and outputs its stored value.
        """
        # Must return a list with a value for each output node
        return [self.value]

    def mouseDoubleClickEvent(self, event):
        """
        Overrides the base class method to allow editing the number.
        """
        # Use a QInputDialog to get a new value from the user
        new_value, ok = QInputDialog.getDouble(
            None,
            "Edit Number Block",
            "Enter a new value:",
            self.value,
            decimals=2
        )

        # If the user clicked "OK", update the value and the display text
        if ok:
            self.value = new_value
            self.update_text()