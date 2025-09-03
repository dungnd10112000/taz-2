from kivy.uix.boxlayout import BoxLayout
import pandas as pd

from ui.widgets.control_panel import ControlPanel
from ui.widgets.chart_widget import ChartWidget
from core.file_handler import AsyncFileLoader
from core.data_processor import DataProcessor

class MainLayout(BoxLayout):
    """The root widget of the application, combining the control panel and the chart."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.df = None
        self.metric_widgets = {}

        # Initialize backend components
        self.data_processor = DataProcessor()
        self.file_loader = AsyncFileLoader(on_complete_callback=self.on_file_loaded)

        # Build UI
        self.control_panel = ControlPanel(app_logic=self)
        self.chart_widget = ChartWidget(span_select_callback=self.on_span_select)
        
        self.add_widget(self.control_panel)
        self.add_widget(self.chart_widget)

    def open_file_chooser(self, instance):
        # This logic will be expanded to use a Kivy-based file chooser
        # For now, it triggers the async loader with a placeholder path
        # In a real scenario, a file chooser popup would provide the path.
        # This part needs to be connected to a real file chooser widget.
        pass # To be implemented in the main App class

    def on_file_loaded(self, status, data):
        if status == 'success':
            self.df = data
            self.update_metrics_selection()
            self.update_time_spinners()
            self.update_chart()
        else:
            # Handle error, e.g., show a popup
            print(f"File loading failed: {data}")

    def update_metrics_selection(self):
        # Logic to populate the metrics checkboxes in the control panel
        if self.df is not None:
            # This is a simplified example. The actual implementation would be more robust.
            metrics = {m: m for m in FEATURES['target_metrics'] if any(m in col for col in self.df.columns)}
            self.control_panel.update_metrics(metrics)

    def update_time_spinners(self):
        if self.df is not None:
            time_values = sorted(pd.to_datetime(self.df['Start Time'].unique()))
            time_strings = [ts.strftime('%Y-%m-%d %H:%M:%S') for ts in time_values]
            self.control_panel.start_time_spinner.values = time_strings
            self.control_panel.end_time_spinner.values = time_strings
            if time_strings:
                self.control_panel.start_time_spinner.text = time_strings[0]
                self.control_panel.end_time_spinner.text = time_strings[-1]

    def update_chart(self, *args):
        if self.df is None: return
        
        selected_metrics = [key for key, chk in self.metric_widgets.items() if chk.active]
        
        # Filter dataframe based on spinners
        start_time = pd.to_datetime(self.control_panel.start_time_spinner.text)
        end_time = pd.to_datetime(self.control_panel.end_time_spinner.text)
        view_df = self.df[(self.df['Start Time'] >= start_time) & (self.df['Start Time'] <= end_time)]

        # Process for performance
        processed_df = self.data_processor.process_large_dataset(view_df)

        self.chart_widget.update_chart(processed_df, selected_metrics)

    def on_span_select(self, xmin, xmax):
        # Callback from ChartManager when a span is selected for zooming
        start_dt = mdates.num2date(xmin).replace(tzinfo=None)
        end_dt = mdates.num2date(xmax).replace(tzinfo=None)
        
        df_times = pd.to_datetime(self.df['Start Time'])
        start_idx = (df_times - start_dt).abs().idxmin()
        end_idx = (df_times - end_dt).abs().idxmin()

        self.control_panel.start_time_spinner.text = str(self.df.loc[start_idx, 'Start Time'])
        self.control_panel.end_time_spinner.text = str(self.df.loc[end_idx, 'Start Time'])
        # The spinner's on_text change will trigger the update_chart call

    def reset_view(self, *args):
        self.update_time_spinners()
        self.update_chart()

    def select_all_metrics(self, *args):
        for chk in self.metric_widgets.values():
            chk.active = True
        self.update_chart()

    def export_report(self, file_type):
        # Placeholder for triggering the export logic
        print(f"Exporting to {file_type}")
