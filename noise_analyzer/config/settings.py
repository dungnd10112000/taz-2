import os
import json
import platform
from datetime import datetime

class SettingsManager:
    """Manages loading and saving user-configurable settings."""
    def __init__(self, app_name="NoiseAnalyzer"):
        self.app_name = app_name
        self.config_file = self._get_config_path()
        self.default_settings = {
            'theme': 'light',
            'language': 'vi',
            'max_points': 5000,
            'auto_save': True,
            'export_dpi': 300,
            'chart_colors': ['#146EB4', '#FF9900', '#28A745', '#DC3545'],
            'recent_files': [],
            'window_geometry': {'width': 1280, 'height': 768}
        }
        self.settings = self.load_settings()

    def _get_config_path(self) -> str:
        """Returns the path to the settings configuration file."""
        if platform.system().lower() == 'windows':
            appdata = os.environ.get('APPDATA')
            if appdata:
                target_dir = os.path.join(appdata, self.app_name)
                os.makedirs(target_dir, exist_ok=True)
                return os.path.join(target_dir, 'settings.json')
        # Fallback for other systems or if APPDATA is not set
        return os.path.join(os.path.expanduser("~"), f".{self.app_name.lower()}_settings.json")

    def load_settings(self) -> dict:
        """Loads settings from the JSON file, falling back to defaults."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Merge with defaults to ensure all keys are present
                    return {**self.default_settings, **loaded}
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading settings file: {e}. Using defaults.")
        return self.default_settings.copy()

    def save_settings(self):
        """Saves the current settings to the JSON file."""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2)
        except IOError as e:
            print(f"Error saving settings: {e}")

    def get(self, key, default=None):
        """Gets a setting value by key."""
        return self.settings.get(key, default)

    def set(self, key, value):
        """Sets a setting value by key and saves it."""
        self.settings[key] = value
        self.save_settings()
