# nodeforge/gui/main_window.py

import sys
from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QToolBar, QMessageBox
from PyQt6.QtGui import QAction

# --- Import custom components from our project structure ---
from nodeforge.core.registry import BlockRegistry
from nodeforge.gui.sidebar import Sidebar
from nodeforge.gui.canvas import Canvas
from nodeforge.gui.dialogs.block_generator_dialog import BlockGeneratorDialog
from nodeforge.gui.dialogs.python_function_browser_dialog import PythonFunctionBrowserDialog

# This is still needed if you want to reset the counter from here.
# A better long-term solution would be to manage this within a session class.
from nodeforge.core.block_base import BLOCK_ID_COUNTER


class MainWindow(QMainWindow):
    """
    The main application window. It orchestrates the creation of all UI
    elements and manages the overall application state.
    """

    def __init__(self):
        super().__init__()

        # --- Core Application Initialization ---
        self._initialize_blocks()

        # --- UI Setup ---
        self._setup_ui()
        self._create_widgets()
        self._create_toolbar()

        # Place widgets into the main layout
        self.main_layout.addWidget(self.sidebar)
        self.main_layout.addWidget(self.canvas)

    def _setup_ui(self):
        """Initializes window properties and main layout."""
        self.setWindowTitle("NodeForge - Visual Dataflow Editor")
        self.setGeometry(100, 100, 1600, 900)

        # Create the central widget and the main horizontal layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

    def _initialize_blocks(self):
        """Uses the BlockRegistry to discover all available blocks."""
        self.registry = BlockRegistry()
        # self.available_blocks will be a dictionary like {'Number': NumberBlock, ...}
        self.available_blocks = self.registry.discover_blocks()

    def _create_widgets(self):
        """Creates the main UI components (Sidebar and Canvas)."""
        # Pass the dictionary of discovered blocks to the Sidebar.
        # It will use the keys ('Number', 'Operator', etc.) to create the labels.
        self.sidebar = Sidebar(self.available_blocks)

        # The Canvas needs the block registry so it knows which class to instantiate
        # when a block is dropped from the sidebar.
        self.canvas = Canvas(self.available_blocks)

    def _create_toolbar(self):
        """Creates the main toolbar and its actions."""
        toolbar = QToolBar("Main Tools")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        # --- Run Action ---
        # The evaluation logic now resides entirely within the Canvas.
        run_action = QAction("▶ Run Evaluation", self)
        run_action.setToolTip("Execute the graph and calculate the outputs")
        run_action.triggered.connect(self.canvas.evaluate_graph)
        toolbar.addAction(run_action)

        save_action = QAction("|| Save Project", self)
        save_action.setToolTip("Save the existing Project")
        save_action.triggered.connect(self.canvas.save_project)
        toolbar.addAction(save_action)

        load_action = QAction("|- Load Project", self)
        load_action.setToolTip("Load Project")
        load_action.triggered.connect(self.canvas.load_project)
        toolbar.addAction(load_action)

        # --- Clear Action ---
        # The main window is a good place to handle application-level actions like clearing.
        clear_action = QAction("❌ Clear Canvas", self)
        clear_action.setToolTip("Remove all blocks and connections from the canvas")
        clear_action.triggered.connect(self.clear_canvas)
        toolbar.addAction(clear_action)

        toolbar.addSeparator()

        # --- Create Block Action ---
        create_block_action = QAction("🛠️ Create New Block", self)
        create_block_action.setToolTip("Automatically generate a new block file")
        create_block_action.triggered.connect(self.show_block_generator_dialog)
        toolbar.addAction(create_block_action)

        # --- Python Function Browser Action ---
        python_func_action = QAction("🐍 Python Function Browser", self)
        python_func_action.setToolTip("Browse and generate blocks from Python functions")
        python_func_action.triggered.connect(self.show_python_function_browser)
        toolbar.addAction(python_func_action)

    def clear_canvas(self):
        """
        Clears all items from the canvas and resets the global block counter.
        Prompts the user for confirmation first.
        """
        reply = QMessageBox.question(
            self,
            'Clear Canvas',
            "Are you sure you want to remove all blocks and connections?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        self.canvas.clear_scene()  # A dedicated method on the canvas is cleaner

    def show_block_generator_dialog(self):
        """
        Launches the automated dialog for creating new block files.
        """
        # The dialog is modal, so it will block until the user is done.
        dialog = BlockGeneratorDialog(self)
        # Connect the block generated signal to our handler
        dialog.block_generated.connect(self.on_new_block_generated)
        dialog.exec()

    def show_python_function_browser(self):
        """
        Launches the Python Function Browser dialog for generating blocks
        from Python built-in and standard library functions.
        """
        dialog = PythonFunctionBrowserDialog(self)
        # Connect the block generated signal to our handler
        dialog.block_generated.connect(self.on_new_block_generated)
        dialog.exec()  # Modal dialog
    
    def on_new_block_generated(self, file_path, block_name):
        """
        Called when a new block is generated from the Python Function Browser.
        Hot-reloads the block without requiring application restart.
        
        Args:
            file_path (str): Path to the generated block file
            block_name (str): Name of the generated block
        """
        print(f"\n--- Hot-reloading new block: {block_name} ---")
        
        # Reload the block file
        registered_name = self.registry.reload_single_file(file_path)
        
        if registered_name:
            # Update the available_blocks dictionary
            self.available_blocks[registered_name] = self.registry.blocks[registered_name]
            
            # Update the sidebar to show the new block
            self.sidebar.add_new_block(registered_name)
            
            # Update the canvas's block registry reference
            self.canvas.block_registry = self.available_blocks
            
            print(f"✓ Block '{registered_name}' is now available in the sidebar!")
            
            # Show success message
            QMessageBox.information(
                self,
                "Block Ready!",
                f"The block '{registered_name}' has been added successfully!\n\n"
                f"You can now drag it from the sidebar onto the canvas."
            )
        else:
            print(f"✗ Failed to reload block from {file_path}")
            QMessageBox.warning(
                self,
                "Reload Failed",
                f"Could not load the new block '{block_name}'.\n\n"
                f"Please check the console for errors."
            )