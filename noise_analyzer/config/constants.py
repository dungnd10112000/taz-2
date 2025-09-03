#-*- coding: utf-8 -*-

"""Static configuration data for the Noise Analyzer application."""

COLORS = {
    'primary': '#146EB4',
    'background': '#FFFFFF',
    'background_light': '#F8F9FA',
    'text_light': '#FFFFFF',
    'text_primary': '#00204D',
    'text_secondary': '#00204D',
    'text_muted': '#6C757D',
    'border': '#AAAAAA'
}

LAYOUT = {
    'window_width': 1280,
    'window_height': 768,
    'left_panel_width': 380,
    'padding_medium': 10,
    'chart_figure_width': 10,
    'chart_figure_height': 4.5,
    'chart_dpi': 100,
}

TEXTS = {
    'app_title': "Tecotec Noise Level Analyzer",
    'file_section_title': 'Tệp dữ liệu',
    'import_file_btn': 'Chọn tệp...',
    'drag_drop_text': 'Nhấn để chọn tệp (.rnd)',
    'metrics_section_title': 'Chỉ số',
    'show_all_btn': 'Chọn tất cả',
    'controls_section_title': 'Điều khiển',
    'reset_view_btn': 'Đặt lại',
    'info_section_title': 'Thông tin điểm',
    'export_section_title': 'Xuất biểu đồ',
    'export_pdf_btn': 'Xuất PDF',
    'export_jpg_btn': 'Xuất JPG',
    'chart_section_title': 'Biểu đồ',
    'chart_placeholder': 'Chưa có dữ liệu để hiển thị',
    'chart_xlabel': 'Thời gian',
    'chart_ylabel': 'Mức ồn (dB)',
    'chart_title': 'Biểu đồ mức ồn theo thời gian',
    'load_success': 'Đã tải tệp: {file_name}',
    'load_error': 'Lỗi khi tải tệp: {error}',
    'export_success': 'Đã lưu biểu đồ: {file_path}',
    'export_error': 'Lỗi khi xuất biểu đồ: {error}',
    'file_too_large': 'Tệp quá lớn.',
    'no_data_error': 'Không có dữ liệu.',
    'no_start_time_error': 'Thiếu cột Start Time.',
    'metric_lp': 'Lp(Main)',
    'metric_leq': 'Leq(Main)',
    'metric_lmax': 'Lmax(Main)',
    'metric_lmin': 'Lmin(Main)',
    'metric_lpeak': 'Lpeak(Main)',
    'metric_lleq': 'LIeq(Main)',
}

FEATURES = {
    'max_file_size_mb': 10,
    'target_metrics': ['Lp(Main)', 'Leq(Main)', 'Lmax(Main)', 'Lmin(Main)', 'Lpeak(Main)', 'LIeq(Main)'],
    'export_dpi': 150,
    'export_bbox_inches': 'tight',
    'max_points_initial': 5000, # For initial load
    'max_points_resample': 2000, # For resampling on zoom
}

CHART_CONFIG = {
    'chart_colors': ['#146EB4', '#FF9900', '#28A745', '#DC3545', '#6F42C1', '#17A2B8'],
    'line_width': 1.5,
    'legend_position': 'best',
    'grid_alpha': 0.25,
    'grid_color': '#E0E0E0',
    'max_ticks': 10,
    'tick_font_size': 9,
    'chart_title_font_size': 14,
}

def get_text(key, **kwargs):
    """Retrieves a text string from the TEXTS dictionary."""
    return TEXTS.get(key, key).format(**kwargs)

def get_chart_colors():
    """Returns the list of colors for the chart."""
    return CHART_CONFIG['chart_colors']
