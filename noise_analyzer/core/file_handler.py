import pandas as pd
import os
from kivy.clock import Clock
from threading import Thread
import queue

class AsyncFileLoader:
    """Handles loading and basic parsing of data files in a background thread."""
    def __init__(self, on_complete_callback):
        self.on_complete = on_complete_callback
        self.result_queue = queue.Queue()

    def _load_and_process_file(self, file_path, max_file_size_mb):
        """The actual file processing logic that runs in the worker thread."""
        try:
            # 1. Check file size
            file_size = os.path.getsize(file_path)
            if file_size > max_file_size_mb * 1024 * 1024:
                raise ValueError(f"File size exceeds {max_file_size_mb}MB limit.")

            # 2. Read and parse the file using pandas
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                first_line = f.readline()
            
            na_tokens = ['-.-', '-', ' -.-', ' -']
            df = pd.read_csv(
                file_path,
                encoding='utf-8-sig',
                sep=',',
                skipinitialspace=True,
                na_values=na_tokens,
                skiprows=1 if 'CSV' in first_line else 0
            )
            
            # 3. Basic data cleaning and validation
            df.columns = df.columns.str.strip()
            if 'Measurement Time' in df.columns:
                df = df.drop(columns=['Measurement Time'])
            
            if df.empty:
                raise ValueError("No data found in the file.")
            if 'Start Time' not in df.columns:
                raise ValueError("'Start Time' column not found.")

            df['Start Time'] = pd.to_datetime(df['Start Time'], errors='coerce')
            df.dropna(subset=['Start Time'], inplace=True)
            
            if df.empty:
                raise ValueError("Could not parse any valid dates from 'Start Time' column.")

            self.result_queue.put(('success', df))

        except Exception as e:
            self.result_queue.put(('error', str(e)))

    def load_file(self, file_path: str, max_file_size_mb: int):
        """Starts the asynchronous file loading process."""
        # Clear the queue before starting a new load
        while not self.result_queue.empty():
            try:
                self.result_queue.get_nowait()
            except queue.Empty:
                break
        
        # Start the background thread
        worker_thread = Thread(
            target=self._load_and_process_file, 
            args=(file_path, max_file_size_mb)
        )
        worker_thread.daemon = True
        worker_thread.start()
        
        # Schedule the UI update check
        Clock.schedule_interval(self._check_for_result, 0.1)

    def _check_for_result(self, dt):
        """Periodically checks the queue for a result from the worker thread."""
        try:
            status, data = self.result_queue.get_nowait()
            # Pass the result to the main application thread via the callback
            self.on_complete(status, data)
            # Stop this scheduled check
            return False
        except queue.Empty:
            # No result yet, continue checking
            return True
