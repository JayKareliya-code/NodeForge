# nodeforge/core/worker.py
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot


class Worker(QObject):
    """
    A generic worker for executing long-running tasks in a separate thread.
    Communicates with the main thread via signals.
    """
    # Signal to emit when the task is finished. Can carry any result object.
    finished = pyqtSignal(object)

    # Signal to emit if an error occurs. Carries the error message string.
    error = pyqtSignal(str)

    # Signal to emit for progress updates. Carries an integer (0-100).
    progress = pyqtSignal(int)

    def __init__(self, function_to_run, *args, **kwargs):
        super().__init__()
        self.function_to_run = function_to_run
        self.args = args
        self.kwargs = kwargs
        self.is_cancelled = False

    @pyqtSlot()
    def run(self):
        """Executes the task."""
        try:
            # Add a way for the function to report progress if it's designed to
            self.kwargs['progress_callback'] = self.progress.emit

            result = self.function_to_run(*self.args, **self.kwargs)

            if not self.is_cancelled:
                self.finished.emit(result)

        except Exception as e:
            # Emit the error signal with a detailed message
            error_message = f"Error in worker thread: {type(e).__name__}: {e}"
            print(error_message)  # Also log to console for debugging
            self.error.emit(error_message)

    def cancel(self):
        """Signals the worker to abort the task."""
        self.is_cancelled = True