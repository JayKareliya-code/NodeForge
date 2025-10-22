# nodeforge/gui/canvas.py
import json
import traceback
from PyQt6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsLineItem, QFileDialog
)
from PyQt6.QtGui import QPainter, QPen
from PyQt6.QtCore import Qt, QLineF, QPoint, QPointF

from nodeforge.core.block_base import NodeItem, BlockItemBase
from nodeforge.blocks.core.output_blocks import DisplayBlock, SmartOutputBlock
from nodeforge.gui.connection import ConnectionLine


class Canvas(QGraphicsView):
    """
    QGraphicsView that:
     - Pans with middle-mouse drag
     - Draws connections with left-click/drag
     - Zooms in/out smoothly around the mouse cursor (CAD-style)
    """

    def __init__(self, block_registry, parent=None):
        super().__init__(parent)

        self.block_registry   = block_registry
        self.evaluation_cache = {}

        # -- Scene setup
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        # -- Interaction state
        self._panning             = False
        self._pan_start           = QPointF()
        self.start_node           = None
        self.temp_connection_line = None

        # -- View appearance
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setStyleSheet("background-color: #E9E9E9; border:1px solid #AAA;")
        self.setAcceptDrops(True)

        # We do our own zoom anchoring — disable built-in anchors
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.NoAnchor)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.NoAnchor)

        # Show scrollbars when needed
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Start at identity scale
        self.scale(1.0, 1.0)


    def wheelEvent(self, event):
        """
        Zoom in/out around the mouse cursor.
        Algorithm:
         1) Record scene point under mouse (scene_focus)
         2) Compute new total scale factor
         3) Compute new view-center so that scene_focus maps back to the same viewport pixel
         4) Apply scale(...) then centerOn(...)
        """
        # 1) Scene point under mouse
        vp_mouse_pt = event.position().toPoint()
        scene_focus = self.mapToScene(vp_mouse_pt)

        # 2) Zoom factor
        zoom_in  = 1.15
        zoom_out = 1.0 / zoom_in
        factor  = zoom_in if event.angleDelta().y() > 0 else zoom_out

        # 3) Compute new total scale
        old_transform = self.transform()
        old_scale     = old_transform.m11()  # assuming uniform X/Y scale
        new_scale     = old_scale * factor

        # 4) Compute where the view center must move so scene_focus stays under the mouse
        vp_rect   = self.viewport().rect()
        vp_center = vp_rect.center()      # QPoint
        delta_vp  = QPointF(vp_mouse_pt - vp_center)
        # In scene-units the offset we must apply to the center:
        #    offset_scene = delta_vp / new_scale
        offset_scene = QPointF(delta_vp.x() / new_scale,
                               delta_vp.y() / new_scale)
        # New scene center:
        new_center = scene_focus - offset_scene

        # 5) Apply the scale, then re-center
        self.scale(factor, factor)
        self.centerOn(new_center)


    def mousePressEvent(self, event):
        # -- Middle mouse: start panning
        if event.button() == Qt.MouseButton.MiddleButton:
            self._panning    = True
            self._pan_start  = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return

        # -- Left mouse over a NodeItem: start drawing a connection
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.position().toPoint())
            if isinstance(item, NodeItem):
                self.start_node = item
                self.temp_connection_line = QGraphicsLineItem()
                self.temp_connection_line.setPen(
                    QPen(Qt.GlobalColor.darkGray, 2, Qt.PenStyle.DashLine)
                )
                self.scene.addItem(self.temp_connection_line)
                # initialize
                line = QLineF(
                    self.start_node.get_scene_position(),
                    self.mapToScene(event.position().toPoint())
                )
                self.temp_connection_line.setLine(line)
                return

        super().mousePressEvent(event)


    def mouseMoveEvent(self, event):
        # -- Panning
        if self._panning:
            delta = event.position() - self._pan_start
            self._pan_start = event.position()
            # invert for natural drag
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - int(delta.x())
            )
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - int(delta.y())
            )
            return

        # -- Drawing temp connection
        if self.temp_connection_line and self.start_node:
            line = QLineF(
                self.start_node.get_scene_position(),
                self.mapToScene(event.position().toPoint())
            )
            self.temp_connection_line.setLine(line)
            return

        super().mouseMoveEvent(event)


    def mouseReleaseEvent(self, event):
        # -- End panning
        if self._panning and event.button() == Qt.MouseButton.MiddleButton:
            self._panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            return

        # -- End connection drawing
        if self.temp_connection_line and event.button() == Qt.MouseButton.LeftButton:
            self.scene.removeItem(self.temp_connection_line)
            self.temp_connection_line = None

            end_item = self.itemAt(event.position().toPoint())
            if isinstance(end_item, NodeItem):
                start, end = self.start_node, end_item
                if start.node_type == 'input' and end.node_type == 'output':
                    start, end = end, start

                valid = (
                    start.node_type == 'output' and
                    end.node_type   == 'input' and
                    start.parent_block != end.parent_block and
                    end.parent_block.connections_in[end.index] is None
                )
                if valid:
                    conn = ConnectionLine(start, end)
                    self.scene.addItem(conn)
                    start.parent_block.connections_out[start.index] = conn
                    end.parent_block.connections_in[end.index]   = conn

            self.start_node = None
            return

        super().mouseReleaseEvent(event)


    # --- The rest of your drag/drop, keyboard, and evaluation logic unchanged ---

    def clear_scene(self):
        self.scene.clear()
        self.start_node = None
        self.temp_connection_line = None

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasText():
            name = event.mimeData().text()
            cls  = self.block_registry.get(name)
            if cls:
                pos = self.mapToScene(event.position().toPoint())
                node = cls(pos=pos)
                self.scene.addItem(node)
                event.acceptProposedAction()
            else:
                print(f"Unknown block: {name}")
                event.ignore()
        else:
            event.ignore()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete:
            for it in self.scene.selectedItems():
                if isinstance(it, (BlockItemBase, ConnectionLine)):
                    it.delete()
        else:
            super().keyPressEvent(event)

    def evaluate_graph(self):
        print("\n==========================================")
        print("       🚀 EVALUATING GRAPH")
        print("==========================================\n")
        self.evaluation_cache = {}
        
        # Find all terminal blocks (blocks with no outputs)
        terminals = []
        for item in self.scene.items():
            if isinstance(item, BlockItemBase):
                # Terminal blocks have num_outputs = 0
                if item.num_outputs == 0:
                    terminals.append(item)
        
        if not terminals:
            print("⚠️  No terminal blocks found (blocks with no outputs).")
            print("   Add a Display or Smart Output block to see results.")
            print("==========================================\n")
            return
        
        print(f"Found {len(terminals)} terminal block(s):")
        for blk in terminals:
            print(f"  • {blk.BLOCK_NAME} (ID: {blk.id[:8]}...)")
        print()
        
        try:
            for blk in terminals:
                print(f"Evaluating terminal: {blk.BLOCK_NAME}")
                self._get_block_value(blk, set())
                print()
            
            print("==========================================")
            print("       ✅ EVALUATION COMPLETE")
            print("==========================================\n")
            
        except RecursionError:
            print("==========================================")
            print("       ❌ ERROR: CYCLE DETECTED")
            print("==========================================")
            print("Your graph has a circular dependency!")
            print("Check your connections for loops.\n")
            
        except Exception as e:
            print("==========================================")
            print("       ❌ EVALUATION ERROR")
            print("==========================================")
            print(f"Error: {e}")
            traceback.print_exc()
            print()

    def _get_block_value(self, block, visited):
        if block.id in self.evaluation_cache:
            return self.evaluation_cache[block.id]
        if block.id in visited:
            raise RecursionError(f"Cycle @ {block.block_name}")
        visited.add(block.id)

        vals = []
        for conn in block.connections_in:
            if conn:
                up  = conn.start_node.parent_block
                out = self._get_block_value(up, visited.copy())
                idx = conn.start_node.index
                vals.append(out[idx] if out and idx < len(out) else None)
            else:
                vals.append(None)

        res = block.execute(vals)
        self.evaluation_cache[block.id] = res
        return res

    def save_project(self):
        try:
            # Logic to get file path using QFileDialog...
            path, _ = QFileDialog.getSaveFileName(self, "Save Project", "", "NodeForge Projects (*.nfp);;All Files (*)")
            if not path:
                return

            project_data = {"blocks": [], "connections": []}

            # Iterate through all items on the scene
            for item in self.scene.items():
                if isinstance(item, BlockItemBase):
                    project_data["blocks"].append(item.serialize())
                elif isinstance(item, ConnectionLine):
                    # Assumes your ConnectionLine has start_node and end_node attributes
                    conn_data = {
                        "source_block_id": item.start_node.parent_block.id,
                        "source_node_index": item.start_node.index,
                        "target_block_id": item.end_node.parent_block.id,
                        "target_node_index": item.end_node.index,
                    }
                    project_data["connections"].append(conn_data)

            try:
                with open(path, 'w') as f:
                    json.dump(project_data, f, indent=2)
                print(f"Project saved successfully to {path}")
            except IOError as e:
                print(f"Error saving project: {e}")
        except Exception as e:
            print(f"Error While saving the project {e}")

    # In your MainWindow class
    def load_project(self):
        try:
            path, _ = QFileDialog.getOpenFileName(self, "Load Project", "", "NodeForge Projects (*.nfp);;All Files (*)")
            if not path:
                return

            try:
                with open(path, 'r') as f:
                    project_data = json.load(f)
            except (IOError, json.JSONDecodeError) as e:
                print(f"Error loading project file: {e}")
                return

            self.clear_scene()  # A method to clear the scene
            id_to_block_map = {}

            # PASS 1: Create, configure, and place all blocks
            for block_data in project_data.get("blocks", []):
                block_type_name = block_data.get('type_name')
                num_inputs = block_data['state']['num_inputs']
                num_outputs = block_data['state']['num_outputs']
                if not block_type_name:
                    continue

                # # Use your block registry to get the correct class
                # BlockClass = self.block_registry.get_block_class(block_type_name)
                # if not BlockClass:
                #     print(f"Warning: Block type '{block_type_name}' not found. Skipping.")
                #     continue

                # Create a temporary instance at (0,0) with default nodes
                # The deserialize method will fix the nodes later
                blk_cls = self.block_registry.get(block_type_name)
                pos = block_data.get('pos')
                new_block = blk_cls(
                    pos=QPointF(pos['x'], pos['y']),
                )
                # IMPORTANT: Restore the original ID and deserialize state
                new_block.id = block_data['id']
                new_block.deserialize(block_data)  # This updates label, nodes, etc.

                self.scene.addItem(new_block)
                id_to_block_map[new_block.id] = new_block

            # PASS 2: Re-create all connections
            for conn_data in project_data.get("connections", []):
                source_block = id_to_block_map.get(conn_data["source_block_id"])
                target_block = id_to_block_map.get(conn_data["target_block_id"])

                if source_block and target_block:
                    source_node = source_block.output_nodes[conn_data["source_node_index"]]
                    target_node = target_block.input_nodes[conn_data["target_node_index"]]

                    # Create a new connection and add it to the scene
                    connection = ConnectionLine(source_node, target_node)  # Your ConnectionLine class
                    self.scene.addItem(connection)
                    source_node.add_connection(connection)
                    target_node.add_connection(connection)
                    connection.update_line()

            print(f"Project loaded from {path}")
        except Exception as e:
            print(f"Error loading project : {e}")