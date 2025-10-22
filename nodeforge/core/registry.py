# nodeforge/core/registry.py
import os
import importlib.util
import inspect
import sys
from nodeforge.core.block_base import BlockItemBase


# from nodeforge.utils.license_manager import is_pro_license_active # For commercial version

class BlockRegistry:
    def __init__(self):
        self.blocks = {}  # Maps BLOCK_NAME to the block's class

        # --- MODIFICATION: Determine the project root automatically ---
        # We need the project root to create proper module names. We'll define it
        # as the directory that contains the "nodeforge" package folder.
        # This makes the registry robust regardless of where the script is run from.
        try:
            # Get the path of the current file (nodeforge/core/registry.py)
            current_file_path = os.path.abspath(__file__)
            # Go up two directories to get to the 'nodeforge' directory's parent
            self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_file_path)))

            # Add project root to path to ensure consistent imports everywhere
            if self.project_root not in sys.path:
                sys.path.insert(0, self.project_root)

        except Exception as e:
            print(f"!!! CRITICAL: Could not determine project root. Imports may fail. Error: {e}")
            self.project_root = os.getcwd()  # Fallback to current working directory

    def discover_blocks(self):
        """Scans predefined folders for valid block files and registers them."""
        print("--- Discovering Blocks ---")

        # --- MODIFICATION: Use the dynamic project_root to build absolute paths ---
        # This prevents issues with the script's working directory.
        paths_to_scan = [
            os.path.join(self.project_root, "nodeforge", "blocks", "core"),  # Free blocks
            os.path.join(self.project_root, "plugins", "blocks")  # User-created blocks
        ]

        # if is_pro_license_active():
        #     print("Pro license detected. Loading Pro blocks.")
        #     paths_to_scan.append(os.path.join(self.project_root, "nodeforge", "blocks", "pro"))

        for path in paths_to_scan:
            if not os.path.isdir(path):  # Use isdir for clarity
                print(f"Warning: Block directory not found, skipping: {path}")
                continue

            print(f"Scanning directory: {path}")
            for filename in os.listdir(path):
                if filename.endswith(".py") and not filename.startswith("__"):
                    self._register_from_file(os.path.join(path, filename))

        print(f"--- Discovery complete. {len(self.blocks)} blocks registered. ---")
        return self.blocks

    def reload_single_file(self, file_path):
        """
        Reloads a single block file and registers it.
        Used for hot-reloading newly generated blocks without restarting the app.
        
        Args:
            file_path (str): Absolute path to the block file to reload
            
        Returns:
            str: The BLOCK_NAME of the registered block, or None if failed
        """
        try:
            # Get the module name
            rel_path = os.path.relpath(file_path, self.project_root)
            module_name = os.path.splitext(rel_path)[0].replace(os.sep, '.')
            
            # Force reload by removing from cache if it exists
            if module_name in sys.modules:
                del sys.modules[module_name]
            
            # Load the module
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            
            # Find and register the block class
            for name, obj in inspect.getmembers(module, inspect.isclass):
                if issubclass(obj, BlockItemBase) and obj is not BlockItemBase:
                    self.blocks[obj.BLOCK_NAME] = obj
                    print(f"  > Hot-reloaded: '{obj.BLOCK_NAME}' from module '{module_name}'")
                    return obj.BLOCK_NAME
            
            return None
            
        except Exception as e:
            print(f"!!! FAILED to hot-reload block from {file_path}: {e}")
            import traceback
            traceback.print_exc()
            return None

    def _register_from_file(self, file_path):
        # --- THE MAIN FIX: Calculate the proper, fully-qualified module name ---
        # Instead of just the filename, we create a module path like "nodeforge.blocks.core.number"
        # which is the same name Python uses for standard imports. This ensures that
        # isinstance(obj, BlockClass) will work correctly everywhere in the app.
        try:
            # 1. Get the path relative to the project root.
            rel_path = os.path.relpath(file_path, self.project_root)
            # 2. Remove the '.py' extension and replace path separators with dots.
            module_name = os.path.splitext(rel_path)[0].replace(os.sep, '.')

            spec = importlib.util.spec_from_file_location(module_name, file_path)
            # Important check: if the module is already loaded (e.g., by a direct import),
            # we should use the existing one to avoid duplicates.
            if module_name in sys.modules:
                module = sys.modules[module_name]
            else:
                module = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = module  # Add to cache before execution
                spec.loader.exec_module(module)

            # Find all classes in the file that are subclasses of BlockItemBase
            for name, obj in inspect.getmembers(module, inspect.isclass):
                # This check now works reliably because the imported BlockItemBase
                # and the one in the loaded module share the same module path.
                if issubclass(obj, BlockItemBase) and obj is not BlockItemBase:
                    self.blocks[obj.BLOCK_NAME] = obj
                    # Print the correct module name for better debugging
                    print(f"  > Registered: '{obj.BLOCK_NAME}' from module '{module_name}'")

        except Exception as e:
            print(f"!!! FAILED to load block from {file_path}: {e}")
            import traceback
            traceback.print_exc()