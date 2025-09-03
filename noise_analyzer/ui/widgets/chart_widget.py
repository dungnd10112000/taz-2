from kivy.uix.boxlayout import BoxLayout
from kivy_garden.matplotlib.backend_kivyagg import FigureCanvasKivyAgg

from core.chart_manager import ChartManager

class ChartWidget(BoxLayout):
    """A Kivy widget that contains the Matplotlib chart."""
    def __init__(self, span_select_callback, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        
        # Create the ChartManager which handles all plotting logic
        self.chart_manager = ChartManager(span_select_callback=span_select_callback)
        
        # Create the Kivy-compatible canvas from the Matplotlib figure
        self.chart_canvas = FigureCanvasKivyAgg(self.chart_manager.figure)
        self.add_widget(self.chart_canvas)
        
        # Attach the span selector for zooming
        self.chart_manager.attach_span_selector()

    def update_chart(self, df, selected_metrics):
        """Public method to trigger a chart update."""
        self.chart_manager.update_chart(df, selected_metrics)

    def create_empty_chart(self):
        """Resets the chart to its empty state."""
        self.chart_manager.create_empty_chart()
