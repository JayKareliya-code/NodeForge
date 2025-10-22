# nodeforge/core/block_base.py
import uuid

from PyQt6.QtWidgets import QGraphicsItem, QGraphicsRectItem, QGraphicsTextItem, QGraphicsEllipseItem, QDialog
from PyQt6.QtGui import QColor, QBrush, QPen, QFont
from PyQt6.QtCore import Qt, QRectF  # Import QRectF for easier rect manipulation

# Import the new settings dialog
from nodeforge.gui.dialogs.block_settings_dialog import BlockSettingsDialog

# --- A global counter to ensure every block instance has a unique ID ---
# This is the single, authoritative place for this counter.
BLOCK_ID_COUNTER = 0


class NodeItem(QGraphicsEllipseItem):
    """
    Represents a single input or output node (the connection socket) on a block.
    This class is managed entirely by BlockItemBase.
    """

    def __init__(self, parent_block, node_type, index, y_pos, label=None):
        # Initialize the ellipse, centered at (0,0) for easy positioning.
        super().__init__(-5, -5, 10, 10)
        self.setParentItem(parent_block)

        self.parent_block = parent_block
        self.node_type = node_type  # 'input' or 'output'
        self.index = index  # The socket number (0, 1, 2...).
        self.label = label  # Optional label for the node

        # Position the node on the left or right edge of the parent block.
        # Use parent_block.rect().width() for dynamic positioning
        x = 0 if node_type == 'input' else parent_block.rect().width()
        self.setPos(x, y_pos)

        # Set appearance based on type.
        color = QColor("#e74c3c") if node_type == 'input' else QColor("#3498db")
        self.setBrush(QBrush(color))
        self.setPen(QPen(Qt.GlobalColor.black, 1))

        self.connections = []
        
        # Create label text if provided
        self.label_item = None
        if label:
            self.label_item = QGraphicsTextItem(label, self)
            self.label_item.setDefaultTextColor(Qt.GlobalColor.darkGray)
            self.label_item.setFont(QFont("Arial", 7))
            self._update_label_position()
    
    def _update_label_position(self):
        """Positions the label text next to the node."""
        if self.label_item:
            text_rect = self.label_item.boundingRect()
            if self.node_type == 'input':
                # Position label to the right of input node
                self.label_item.setPos(8, -text_rect.height() / 2)
            else:
                # Position label to the left of output node
                self.label_item.setPos(-text_rect.width() - 8, -text_rect.height() / 2)
    
    def set_label(self, label):
        """Updates or sets the node label."""
        self.label = label
        if label:
            if not self.label_item:
                self.label_item = QGraphicsTextItem(label, self)
                self.label_item.setDefaultTextColor(Qt.GlobalColor.darkGray)
                self.label_item.setFont(QFont("Arial", 7))
            else:
                self.label_item.setPlainText(label)
            self._update_label_position()
        elif self.label_item:
            # Remove label if set to None/empty
            self.label_item.setParentItem(None)
            if self.label_item.scene():
                self.label_item.scene().removeItem(self.label_item)
            self.label_item = None

    def get_scene_position(self):
        """Calculates the absolute center position of the node in the scene."""
        return self.mapToScene(self.boundingRect().center())

    def add_connection(self, connection):
        """Registers a connection line with this node."""
        if connection not in self.connections:
            self.connections.append(connection)

    def remove_connection(self, connection):
        """Unregisters a connection line from this node."""
        if connection in self.connections:
            self.connections.remove(connection)

    def remove_all_connections(self):
        """Removes all connections from this node."""
        # Create a copy of the list to avoid modifying while iterating
        connections_copy = self.connections.copy()
        for conn in connections_copy:
            if conn and conn.scene():  # Check if connection still exists in scene
                conn.delete()  # Call delete method on ConnectionLine (assuming it has one)


class BlockItemBase(QGraphicsRectItem):
    """
    The Generic Base Class for ALL blocks in the application.
    Handles common functionality: drawing, node creation, movement, connections, and basic settings.
    """
    BLOCK_NAME = "Base Block"  # Class variable for the block type name
    
    # Optional: Define input and output labels for the block
    # Subclasses can override these to provide meaningful labels
    INPUT_LABELS = []   # e.g., ["x", "y"] or ["value1", "value2"]
    OUTPUT_LABELS = []  # e.g., ["result", "remainder"]

    def __init__(self, block_name, pos, num_inputs, num_outputs, color=QColor("#95a5a6")):
        # Store initial block dimensions (width is fixed for now, height is dynamic)
        self.block_width = 150
        self.node_spacing = 20  # Vertical spacing for nodes
        self.min_height_no_nodes = 40  # Minimum height if no nodes, to accommodate text

        # Internal properties to store current block state
        self.block_type_name = block_name  # The static, unchangeable type name (e.g., "Operator")
        self.block_label = block_name  # The user-editable label (initially same as type name)
        self.num_inputs = num_inputs  # Current number of inputs
        self.num_outputs = num_outputs  # Current number of outputs

        # Calculate initial height based on node count
        initial_height = self.calculate_block_height(num_inputs, num_outputs)
        super().__init__(0, 0, self.block_width, initial_height)

        # --- Graphics and Item Flags ---
        self.setPos(pos)
        self.setBrush(QBrush(color))
        self.setPen(QPen(Qt.GlobalColor.black, 2))
        self.setFlags(
            self.GraphicsItemFlag.ItemIsMovable |
            self.GraphicsItemFlag.ItemIsSelectable |
            self.GraphicsItemFlag.ItemSendsGeometryChanges
        )

        # --- Assign a Unique ID ---
        # global BLOCK_ID_COUNTER
        # self.id = BLOCK_ID_COUNTER
        # BLOCK_ID_COUNTER += 1

        self.id = uuid.uuid4().hex

        # --- Child Items (Nodes and Text) ---
        self.input_nodes = []
        self.output_nodes = []
        self._create_nodes(self.num_inputs, self.num_outputs)  # Create nodes based on initial counts
        self._create_text_label()  # Create text label

        # --- Connection Management ---
        # Initialize lists to hold references to ConnectionLine objects.
        # These will be updated when nodes are recreated.
        self.connections_in = [None] * num_inputs
        self.connections_out = [None] * num_outputs

    def serialize(self):
        """
        Converts the block's state into a dictionary for saving.
        Subclasses should call this method and then add their own specific data to the 'state' dict.
        """
        # The base state includes everything needed to reconstruct the block's visual appearance and connectivity.
        base_state = {
            'block_label': self.block_label,
            'num_inputs': self.num_inputs,
            'num_outputs': self.num_outputs,
        }

        return {
            'id': self.id,
            'type_name': self.block_type_name,  # The registered name of the block (e.g., "Operator")
            'pos': {'x': self.pos().x(), 'y': self.pos().y()},
            'state': base_state  # Subclasses will add to this dict
        }

    def deserialize(self, data):
        """
        Configures the block's state from a dictionary loaded from a file.
        This leverages the existing `update_block_ui_and_geometry` method.
        Subclasses should restore their own state from `data` first, then call this super method.
        """
        # The loading logic will handle setting the ID and position.
        # This method is for restoring the internal state.
        state_data = data.get('state', {})

        new_label = state_data.get('block_label', self.block_type_name)
        new_num_inputs = state_data.get('num_inputs', self.num_inputs)
        new_num_outputs = state_data.get('num_outputs', self.num_outputs)

        # This single call correctly resizes the block, sets its label, and recreates the nodes.
        self.update_block_ui_and_geometry(new_label, new_num_inputs, new_num_outputs)

    def calculate_block_height(self, num_inputs, num_outputs):
        """Calculates the necessary block height based on node counts."""
        return self.min_height_no_nodes + max(num_inputs, num_outputs, 1) * self.node_spacing

    def _create_nodes(self, num_inputs, num_outputs):
        """Private helper to create and position the input/output nodes."""
        # Remove existing nodes from the scene before clearing the lists
        # This prevents orphaned QGraphicsItems
        for node in self.input_nodes + self.output_nodes:
            if node.scene():
                self.scene().removeItem(node)

        self.input_nodes = []
        self.output_nodes = []

        # Recalculate node positions based on current block height
        current_height = self.rect().height()

        if num_inputs > 0:
            for i in range(num_inputs):
                y_pos = (current_height * (i + 1)) / (num_inputs + 1)
                
                # Get label for this input (if defined)
                label = None
                if hasattr(self, 'INPUT_LABELS') and i < len(self.INPUT_LABELS):
                    label = self.INPUT_LABELS[i]
                elif num_inputs > 1:
                    # Default label if not defined and multiple inputs
                    label = f"in{i}"
                
                node = NodeItem(self, 'input', i, y_pos, label)
                self.input_nodes.append(node)

        if num_outputs > 0:
            for i in range(num_outputs):
                y_pos = (current_height * (i + 1)) / (num_outputs + 1)
                
                # Get label for this output (if defined)
                label = None
                if hasattr(self, 'OUTPUT_LABELS') and i < len(self.OUTPUT_LABELS):
                    label = self.OUTPUT_LABELS[i]
                elif num_outputs > 1:
                    # Default label if not defined and multiple outputs
                    label = f"out{i}"
                
                node = NodeItem(self, 'output', i, y_pos, label)
                self.output_nodes.append(node)

    def _create_text_label(self):
        """Private helper to create and center the block's title."""
        # If text_item already exists, remove it before creating a new one
        if hasattr(self, 'text_item') and self.text_item and self.text_item.scene():
            self.scene().removeItem(self.text_item)

        self.text_item = QGraphicsTextItem(self.block_label, self)
        self.text_item.setDefaultTextColor(Qt.GlobalColor.white)
        self.text_item.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.update_text_position()  # Call helper to position

    def update_text_position(self):
        """Recalculates and sets the position of the text label."""
        if hasattr(self, 'text_item') and self.text_item:
            text_rect = self.text_item.boundingRect()
            # Center the text horizontally within the block's current width
            self.text_item.setPos((self.rect().width() - text_rect.width()) / 2, 5)

    def update_block_ui_and_geometry(self, new_block_label, new_num_inputs, new_num_outputs):
        """
        Updates the block's label, geometry (size), and recreates nodes.
        Deletes existing connections attached to old nodes before recreating.
        """
        # 1. Update the block label
        self.block_label = new_block_label if new_block_label else self.block_type_name  # Use type name if label is empty
        self.update_text()  # This should be overridden by subclasses to include their specific text

        # 2. Handle node and geometry changes ONLY if counts are different
        num_inputs_changed = new_num_inputs != self.num_inputs
        num_outputs_changed = new_num_outputs != self.num_outputs

        if num_inputs_changed or num_outputs_changed:
            # First, remove all connections associated with existing nodes
            # This is crucial before nodes are destroyed/recreated.
            for node in self.input_nodes:
                node.remove_all_connections()
            for node in self.output_nodes:
                node.remove_all_connections()

            # Update stored input/output counts
            self.num_inputs = new_num_inputs
            self.num_outputs = new_num_outputs

            # Calculate new height based on new node counts
            new_height = self.calculate_block_height(self.num_inputs, self.num_outputs)

            # Update block rectangle. This triggers redraw and itemChange.
            self.setRect(QRectF(0, 0, self.block_width, new_height))

            # Re-create nodes based on new counts and updated geometry
            self._create_nodes(self.num_inputs, self.num_outputs)

            # Reset connection tracking lists as nodes have changed
            self.connections_in = [None] * self.num_inputs
            self.connections_out = [None] * self.num_outputs

        # Always ensure text is correctly positioned after any potential size/text changes
        self.update_text_position()

        # Request a scene update to ensure everything redraws correctly
        if self.scene():
            self.scene().update()

    def update_text(self):
        """
        Updates the text displayed on the block. Subclasses should override this
        to include their specific information (e.g., operator, value).
        """
        # Default implementation for base block
        display_name = self.block_label
        if not display_name or display_name == self.BLOCK_NAME:
            display_name = self.BLOCK_NAME
        self.text_item.setPlainText(display_name)
        self.update_text_position()  # Re-center text

    def itemChange(self, change, value):
        """Called by Qt when the item's state changes (e.g., it moves)."""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            # When the block moves, update all connections from its nodes
            for node in self.input_nodes:
                for conn in node.connections:
                    conn.update_line()

            for node in self.output_nodes:
                for conn in node.connections:
                    conn.update_line()

        return super().itemChange(change, value)

    def delete(self):
        """
        Safely removes the block and all its connections from the scene.
        """
        # Remove all connections from input nodes
        for node in self.input_nodes:
            node.remove_all_connections()

        # Remove all connections from output nodes
        for node in self.output_nodes:
            node.remove_all_connections()

        # Clear node lists (nodes removed from scene above)
        self.input_nodes = []
        self.output_nodes = []
        self.connections_in = []
        self.connections_out = []

        # Remove the block from the scene
        if self.scene():
            self.scene().removeItem(self)

    def keyPressEvent(self, event):
        """Handle key press events for the block."""
        if event.key() == Qt.Key.Key_Delete and self.isSelected():
            self.delete()
        else:
            super().keyPressEvent(event)

    def execute(self, input_values):
        """
        THE CORE LOGIC CONTRACT.
        This is a "virtual" method. Subclasses MUST override this method
        to define their specific behavior and computation.
        If a subclass forgets to implement it, this error will be raised.
        """
        raise NotImplementedError(
            f"The block '{self.block_type_name}' has not implemented the 'execute' method."
        )

    def mouseDoubleClickEvent(self, event):
        """
        Opens a generic settings dialog for the block.
        Subclasses can override this to provide specialized dialogs,
        often calling this super method to handle common settings.
        """
        # Get the scene's view to set the dialog's parent, ensuring it's centered
        parent_widget = None
        if self.scene() and self.scene().views():
            parent_widget = self.scene().views()[0]

        # dialog = BlockSettingsDialog(
        #     parent=parent_widget,
        #     block_label=self.block_label,
        #     num_inputs=self.num_inputs,
        #     num_outputs=self.num_outputs
        # )
        #
        # if dialog.exec() == QDialog.DialogCode.Accepted:
        #     settings = dialog.get_settings()
        #     self.update_block_ui_and_geometry(
        #         settings["block_label"],
        #         settings["num_inputs"],
        #         settings["num_outputs"]
        #     )
        # No need to call super() here, as this base class provides the default behavior.
        # Subclasses will call super() if they want this basic behavior alongside their own.