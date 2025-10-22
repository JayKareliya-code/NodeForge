from PyQt6.QtWidgets import QGraphicsLineItem, QGraphicsItem
from PyQt6.QtGui import QPen, QColor
from PyQt6.QtCore import QLineF, Qt


class ConnectionLine(QGraphicsLineItem):
    """
    A QGraphicsLineItem that represents a connection between two NodeItems.
    This refined version improves encapsulation and adds user interactivity.
    """

    def __init__(self, start_node, end_node):
        super().__init__()

        self.start_node = start_node
        self.end_node = end_node

        # --- REFINEMENT: Add interactivity and visual feedback for selection ---
        # This allows the user to click on the line and press 'Delete'.
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)

        # --- Styling ---
        self.default_pen = QPen(QColor("#2c3e50"), 2)
        self.selected_pen = QPen(QColor("#00a8ff"), 3, Qt.PenStyle.DashLine)  # A distinct style for selection
        self.setPen(self.default_pen)
        self.setZValue(-1)

        # --- REFINEMENT: Let the Nodes manage their own connections ---
        # Instead of this class reaching into the parent_block, we tell the
        # node itself to register this connection. This is better encapsulation.
        self.start_node.add_connection(self)
        self.end_node.add_connection(self)

        self.update_line()

    def update_line(self):
        """
        Updates the line's start and end points. This is called by BlockItemBase
        via its itemChange() method whenever a connected block is moved.
        """
        if not self.start_node or not self.end_node:
            return

        # REFINEMENT: Use mapToScene for a more robust position calculation.
        # This correctly translates the node's center point from its local coordinates
        # to the scene's global coordinates.
        start_pos = self.start_node.mapToScene(self.start_node.boundingRect().center())
        end_pos = self.end_node.mapToScene(self.end_node.boundingRect().center())

        self.setLine(QLineF(start_pos, end_pos))

    def paint(self, painter, option, widget=None):
        """Override paint to handle showing the selection state."""
        # If the item is selected by the user, use the highlighted pen.
        self.setPen(self.selected_pen if self.isSelected() else self.default_pen)
        super().paint(painter, option, widget)

    def delete(self):
        """
        Safely removes the connection. It unregisters itself from its nodes
        before removing the item from the scene.
        """
        # --- Unregister from the nodes (the inverse of our new __init__) ---
        self.start_node.remove_connection(self)
        self.end_node.remove_connection(self)

        if self.start_node.node_type == 'output':
            self.start_node.parent_block.connections_out[self.start_node.index] = None

        if self.end_node.node_type == 'input':
            self.end_node.parent_block.connections_in[self.end_node.index] = None

        # --- Remove the visual item from the graphics scene ---
        if self.scene():
            self.scene().removeItem(self)