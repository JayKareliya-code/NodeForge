# nodeforge/core/evaluation.py

def evaluate_graph(blocks, progress_callback=None):
    """
    Evaluates the entire graph using a topological sort.

    Args:
        blocks (list): A list of all BlockItemBase instances on the canvas.
        progress_callback (callable, optional): A function to call with progress (0-100).
    """
    # # ... your logic for topological sort ...
    #
    # execution_order = [...]  # The list of blocks in the correct order
    # total_blocks = len(execution_order)
    #
    # for i, block in enumerate(execution_order):
    #     # ... logic to gather inputs for the block ...
    #
    #     block.execute(input_values)  # Run the block's logic
    #
    #     # Report progress
    #     if progress_callback:
    #         progress_percent = int(((i + 1) / total_blocks) * 100)
    #         progress_callback(progress_percent)
    #
    # # ... return final results ...
    return "Simulation Complete"