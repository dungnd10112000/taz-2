from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, Line
from kivy.utils import get_color_from_hex

from config.constants import get_text, COLORS

class SectionBox(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.bind(minimum_height=self.setter('height'))
        self.padding = (10, 10, 10, 10)
        self.spacing = 10
        with self.canvas.before:
            Color(rgba=get_color_from_hex(COLORS['border']))
            self.border = Line(width=1, rectangle=(self.x, self.y, self.width, self.height))
        self.bind(pos=self._update_border, size=self._update_border)

    def _update_border(self, *args):
        self.border.rectangle = (self.x, self.y, self.width, self.height)

class ControlPanel(ScrollView):
    def __init__(self, app_logic, **kwargs):
        super().__init__(**kwargs)
        self.app = app_logic
        self.size_hint = (None, 1)
        self.width = 380

        # Main container for the scroll view
        layout = BoxLayout(orientation='vertical', size_hint_y=None, padding=10, spacing=10)
        layout.bind(minimum_height=layout.setter('height'))
        self.add_widget(layout)

        # --- Build Sections ---
        self._build_file_section(layout)
        self._build_metrics_section(layout)
        self._build_controls_section(layout)
        self._build_info_section(layout)
        self._build_export_section(layout)

    def _build_file_section(self, parent_layout):
        section = SectionBox()
        section.add_widget(self._create_section_label(get_text('file_section_title')))
        section.add_widget(self._create_action_button(get_text('import_file_btn'), self.app.open_file_chooser))
        # Placeholder for drag-drop area visual
        section.add_widget(Label(text=get_text('drag_drop_text'), color=get_color_from_hex(COLORS['text_muted'])))
        parent_layout.add_widget(section)

    def _build_metrics_section(self, parent_layout):
        section = SectionBox()
        section.add_widget(self._create_section_label(get_text('metrics_section_title')))
        self.metrics_grid = GridLayout(cols=1, size_hint_y=None)
        self.metrics_grid.bind(minimum_height=self.metrics_grid.setter('height'))
        section.add_widget(self.metrics_grid)
        section.add_widget(self._create_action_button(get_text('show_all_btn'), self.app.select_all_metrics))
        parent_layout.add_widget(section)

    def _build_controls_section(self, parent_layout):
        section = SectionBox()
        section.add_widget(self._create_section_label(get_text('controls_section_title')))
        
        grid = GridLayout(cols=2, size_hint_y=None, height=70, spacing=5)
        grid.add_widget(Label(text="Start Time:", color=get_color_from_hex(COLORS['text_primary'])))
        self.start_time_spinner = self._create_spinner("Start")
        grid.add_widget(self.start_time_spinner)
        
        grid.add_widget(Label(text="End Time:", color=get_color_from_hex(COLORS['text_primary'])))
        self.end_time_spinner = self._create_spinner("End")
        grid.add_widget(self.end_time_spinner)
        section.add_widget(grid)

        section.add_widget(self._create_action_button(get_text('reset_view_btn'), self.app.reset_view))
        parent_layout.add_widget(section)

    def _build_info_section(self, parent_layout):
        section = SectionBox()
        section.add_widget(self._create_section_label(get_text('info_section_title')))
        self.tooltip_label = Label(text="", color=get_color_from_hex(COLORS['text_muted']), valign='top', halign='left', size_hint_y=None, height=120)
        self.tooltip_label.bind(size=self.tooltip_label.setter('text_size'))
        section.add_widget(self.tooltip_label)
        parent_layout.add_widget(section)

    def _build_export_section(self, parent_layout):
        section = SectionBox()
        section.add_widget(self._create_section_label(get_text('export_section_title')))
        section.add_widget(self._create_action_button(get_text('export_pdf_btn'), lambda: self.app.export_report('.pdf')))
        section.add_widget(self._create_action_button(get_text('export_jpg_btn'), lambda: self.app.export_report('.jpg')))
        parent_layout.add_widget(section)

    def _create_section_label(self, text):
        return Label(text=text, font_size='14sp', size_hint_y=None, height=25, color=get_color_from_hex(COLORS['text_primary']), halign='left', valign='middle')

    def _create_action_button(self, text, on_press):
        btn = Button(text=text, on_press=on_press, size_hint_y=None, height=35)
        btn.background_normal = ''
        btn.background_color = get_color_from_hex(COLORS['primary'])
        btn.color = get_color_from_hex(COLORS['text_light'])
        return btn

    def _create_spinner(self, default_text):
        spinner = Spinner(text=default_text, size_hint_y=None, height=35, background_color=get_color_from_hex(COLORS['primary']))
        spinner.bind(text=self.app.update_chart)
        return spinner

    def update_metrics(self, metrics):
        self.metrics_grid.clear_widgets()
        for metric_key, label in metrics.items():
            container = BoxLayout(size_hint_y=None, height=30)
            chk = CheckBox(active=True, size_hint_x=None, width=40)
            chk.bind(active=self.app.update_chart)
            container.add_widget(chk)
            container.add_widget(Label(text=label, color=get_color_from_hex(COLORS['text_primary'])))
            self.metrics_grid.add_widget(container)
            self.app.metric_widgets[metric_key] = chk
