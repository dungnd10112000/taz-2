import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import matplotlib.dates as mdates
from matplotlib.dates import AutoDateLocator, AutoDateFormatter
from matplotlib.widgets import SpanSelector

from config.constants import CHART_CONFIG, get_chart_colors, get_text

class ChartManager:
    """Manages all Matplotlib chart creation, plotting, and updating."""
    def __init__(self, span_select_callback):
        self.figure = Figure(figsize=(10, 5), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.span_selector = None
        self.span_select_callback = span_select_callback
        self.create_empty_chart()

    def create_empty_chart(self):
        """Clears the chart and displays a placeholder message."""
        self.ax.clear()
        self.ax.text(0.5, 0.5, get_text('chart_placeholder'), ha='center', va='center', color=CHART_CONFIG['grid_color'])
        self._apply_chart_style(empty=True)
        self.figure.canvas.draw_idle()

    def _apply_chart_style(self, empty=False):
        """Applies consistent styling to the chart axes."""
        self.ax.set_facecolor(CHART_CONFIG.get('background_color', '#FFFFFF'))
        self.figure.set_facecolor(CHART_CONFIG.get('background_color', '#FFFFFF'))
        text_color = CHART_CONFIG.get('text_color', '#000000')

        plt.setp(self.ax.spines.values(), color=text_color)
        plt.setp([self.ax.xaxis.label, self.ax.yaxis.label], color=text_color)
        plt.setp(self.ax.get_xticklabels(), color=text_color, rotation=45, ha='right')
        plt.setp(self.ax.get_yticklabels(), color=text_color)
        self.ax.title.set_color(text_color)

        if not empty:
            self.ax.set_xlabel(get_text('chart_xlabel'))
            self.ax.set_ylabel(get_text('chart_ylabel'))
            self.ax.set_title(get_text('chart_title'))
            self.ax.legend(loc=CHART_CONFIG['legend_position'])
            self.ax.grid(True, alpha=CHART_CONFIG['grid_alpha'], color=CHART_CONFIG['grid_color'])
            locator = AutoDateLocator(maxticks=CHART_CONFIG['max_ticks'])
            self.ax.xaxis.set_major_locator(locator)
            self.ax.xaxis.set_major_formatter(AutoDateFormatter(locator))
        else:
            self.ax.set_xticks([])
            self.ax.set_yticks([])
        
        self.figure.tight_layout()

    def update_chart(self, df, selected_metrics):
        """Draws the main data plot on the chart."""
        if df is None or df.empty or not selected_metrics:
            self.create_empty_chart()
            return

        self.ax.clear()
        chart_colors = get_chart_colors()

        for i, metric in enumerate(selected_metrics):
            col_name_candidates = [col for col in df.columns if metric in col]
            if not col_name_candidates:
                continue
            col_name = col_name_candidates[0]

            # Ensure data is numeric and drop NaNs for plotting
            plot_data = df[[col_name, 'Start Time']].copy()
            plot_data[col_name] = pd.to_numeric(plot_data[col_name], errors='coerce')
            plot_data.dropna(subset=[col_name, 'Start Time'], inplace=True)

            if not plot_data.empty:
                self.ax.plot(
                    plot_data['Start Time'], 
                    plot_data[col_name], 
                    label=metric, 
                    linewidth=CHART_CONFIG['line_width'], 
                    color=chart_colors[i % len(chart_colors)]
                )
        
        self._apply_chart_style()
        self.figure.canvas.draw_idle()

    def attach_span_selector(self):
        """Attaches a SpanSelector to the chart for zooming."""
        self.span_selector = SpanSelector(
            self.ax, 
            self.span_select_callback, 
            'horizontal', 
            useblit=False, 
            props=dict(alpha=0.2, facecolor='#99CCFF'), 
            interactive=True, 
            drag_from_anywhere=True
        )
