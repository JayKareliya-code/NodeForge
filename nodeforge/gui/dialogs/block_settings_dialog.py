# nodeforge/gui/dialogs/block_settings_dialog.py

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QSpinBox, QPushButton, QComboBox, QDialogButtonBox
)
from PyQt6.QtCore import Qt


class BlockSettingsDialog(QDialog):
    """
    Base dialog for generic block settings like label, number of inputs/outputs.
    Subclasses can extend this to add their specific controls.
    """
    def __init__(self, parent=None, block_label="", num_inputs=0, num_outputs=0):
        super().__init__(parent)
        self.setWindowTitle("Block Settings")
        self.setModal(True)  # Make it block interaction with other windows

        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        # --- Block Label Setting ---
        label_layout = QHBoxLayout()
        label_layout.addWidget(QLabel("Block Label:"))
        self.label_input = QLineEdit(block_label)
        self.label_input.setPlaceholderText("Enter a custom name for the block")
        label_layout.addWidget(self.label_input)
        self.main_layout.addLayout(label_layout)

        # --- Number of Inputs Setting ---
        inputs_layout = QHBoxLayout()
        inputs_layout.addWidget(QLabel("Number of Inputs:"))
        self.inputs_spinbox = QSpinBox()
        self.inputs_spinbox.setMinimum(0)  # Allow 0 inputs
        self.inputs_spinbox.setMaximum(20)  # Set a reasonable max (adjust as needed)
        self.inputs_spinbox.setValue(num_inputs)
        inputs_layout.addWidget(self.inputs_spinbox)
        self.main_layout.addLayout(inputs_layout)

        # --- Number of Outputs Setting ---
        outputs_layout = QHBoxLayout()
        outputs_layout.addWidget(QLabel("Number of Outputs:"))
        self.outputs_spinbox = QSpinBox()
        self.outputs_spinbox.setMinimum(0)  # Allow 0 outputs
        self.outputs_spinbox.setMaximum(20)  # Set a reasonable max (adjust as needed)
        self.outputs_spinbox.setValue(num_outputs)
        outputs_layout.addWidget(self.outputs_spinbox)
        self.main_layout.addLayout(outputs_layout)

        # --- Placeholder for custom content from subclasses ---
        # Subclasses can add their widgets to this layout using self.custom_content_layout.addLayout()
        self.custom_content_layout = QVBoxLayout()
        self.main_layout.addLayout(self.custom_content_layout)

        # --- Buttons ---
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        self.main_layout.addWidget(button_box)

        self.setStyleSheet("background-color:black;")

    def get_settings(self):
        """Returns a dictionary of the current settings from the dialog."""
        return {
            "block_label": self.label_input.text().strip(),  # Strip whitespace
            "num_inputs": self.inputs_spinbox.value(),
            "num_outputs": self.outputs_spinbox.value()
        }


class OperatorSettingsDialog(BlockSettingsDialog):
    """
    Specialized dialog for OperatorBlock, inheriting base settings and adding operator selection.
    """

    def __init__(self, parent=None, block_label="", num_inputs=0, num_outputs=0, current_operator="+", operators=None):
        # Call the base class constructor to set up common elements
        super().__init__(parent, block_label, num_inputs, num_outputs)
        self.setWindowTitle("Operator Block Settings")

        if operators is None:
            self.operators = ["+", "-", "*", "/"]
        else:
            self.operators = operators

        # --- Operator selection ---
        operator_layout = QHBoxLayout()
        operator_layout.addWidget(QLabel("Operation:"))
        self.operator_combo = QComboBox()
        self.operator_combo.addItems(self.operators)
        self.operator_combo.setCurrentText(current_operator)
        operator_layout.addWidget(self.operator_combo)

        # Add operator selection to the custom content area provided by the base dialog
        self.custom_content_layout.addLayout(operator_layout)

    def get_settings(self):
        """Returns a dictionary of all settings, including operator."""
        base_settings = super().get_settings()  # Get settings from the base dialog
        base_settings["operator"] = self.operator_combo.currentText()
        return base_settings