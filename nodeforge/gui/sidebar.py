from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtGui import QDrag, QPixmap, QFont
from PyQt6.QtCore import Qt, QMimeData


class DraggableLabel(QLabel):
    """A custom QLabel that can be dragged to create a new block."""

    def __init__(self, block_name, parent=None):
        super().__init__(block_name, parent)
        self.block_name = block_name

        # --- Styling for the label ---
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(40)
        self.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.setStyleSheet("""
            QLabel {
                background-color: #F75A5A; /* A pleasant blue */
                color: white;
                border: 1px solid #4A89DC;
                border-radius: 5px;
                padding: 5px;
            }
            QLabel:hover {
                background-color: #4A89DC; /* Darker blue on hover */
            }
        """)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def mousePressEvent(self, event):
        """Initiates the drag-and-drop operation."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.setCursor(Qt.CursorShape.ClosedHandCursor)

            # Create a QDrag object
            drag = QDrag(self)

            # Set the data to be transferred. This is the crucial part.
            # The text is the key we use in the registry to find the block class.
            mime_data = QMimeData()
            mime_data.setText(self.block_name)
            drag.setMimeData(mime_data)

            # Create a pixmap for a nice visual representation during the drag
            pixmap = QPixmap(self.size())
            self.render(pixmap)
            drag.setPixmap(pixmap)
            # Set the cursor hotspot to the point where the user clicked
            drag.setHotSpot(event.position().toPoint())

            # Execute the drag operation. This will block until the drop is completed.
            drag.exec(Qt.DropAction.CopyAction)

            # Restore the cursor after the drag is finished
            self.setCursor(Qt.CursorShape.OpenHandCursor)


class Sidebar(QWidget):
    """
    The sidebar widget that holds a list of all available, draggable blocks.
    It is populated dynamically based on the blocks discovered by the registry.
    """

    def __init__(self, available_blocks, parent=None):
        super().__init__(parent)
        
        self.available_blocks = available_blocks

        # --- UI Setup ---
        self.setFixedWidth(200)
        self.setStyleSheet("background-color: #F5F7FA;")

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(10)

        self.title_label = QLabel("Available Blocks")
        self.title_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.title_label.setStyleSheet("color:black; background-color: #F5F7FA;")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.title_label)
        
        # Container for block labels
        self.block_labels = []
        
        # Populate initial blocks
        self._populate_blocks()

        # Push all labels to the top
        self.main_layout.addStretch()
    
    def _populate_blocks(self):
        """Populates the sidebar with block labels."""
        # Sort the block names alphabetically for a consistent UI
        for block_name in sorted(self.available_blocks.keys()):
            draggable_label = DraggableLabel(block_name)
            self.main_layout.insertWidget(len(self.block_labels) + 1, draggable_label)
            self.block_labels.append(draggable_label)
    
    def refresh_blocks(self):
        """Refreshes the sidebar to show newly added blocks."""
        # Remove all existing block labels
        for label in self.block_labels:
            label.setParent(None)
            label.deleteLater()
        
        self.block_labels.clear()
        
        # Re-populate with current blocks
        self._populate_blocks()
    
    def add_new_block(self, block_name):
        """Adds a single new block to the sidebar in sorted order."""
        if block_name in [label.block_name for label in self.block_labels]:
            # Block already exists, refresh instead
            self.refresh_blocks()
            return
        
        # Find the correct position to insert (maintain alphabetical order)
        sorted_names = sorted([label.block_name for label in self.block_labels] + [block_name])
        insert_position = sorted_names.index(block_name)
        
        # Create new label
        draggable_label = DraggableLabel(block_name)
        
        # Insert at the correct position (+1 to account for title label)
        self.main_layout.insertWidget(insert_position + 1, draggable_label)
        self.block_labels.insert(insert_position, draggable_label)
        
        print(f"Added '{block_name}' to sidebar at position {insert_position}")