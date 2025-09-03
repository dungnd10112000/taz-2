import os
import sys

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from kivy.app import App
from kivy.core.window import Window

from ui.main_layout import MainLayout
from core.licensing import LicenseManager
from config.settings import SettingsManager
from config.constants import TEXTS, LAYOUT

class NoiseAnalyzerApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.settings_manager = SettingsManager(app_name="TecotecNoiseAnalyzer")
        self.license_manager = LicenseManager()

    def build(self):
        self.title = TEXTS.get('app_title', "Noise Analyzer")
        
        # Set window size from settings or constants
        geom = self.settings_manager.get('window_geometry', LAYOUT)
        Window.size = (geom['width'], geom['height'])
        
        # Perform license check before building the main UI
        if not self.license_manager.validate_license():
            # In a real app, you might show a dedicated license error screen
            # For now, we'll print and exit, though a popup is better.
            print("License validation failed. Application will exit.")
            # self.stop() # This might not work as expected here
            return Label(text="License Validation Failed. Please obtain a valid license.")

        # If license is valid, build the main layout
        return MainLayout()

    def on_stop(self):
        """Called when the app is closing."""
        # Save window geometry before exiting
        self.settings_manager.set('window_geometry', {'width': Window.width, 'height': Window.height})
        print("Application closing. Settings saved.")

if __name__ == '__main__':
    # It's good practice to wrap the app run in a try-except block
    try:
        NoiseAnalyzerApp().run()
    except Exception as e:
        # A fallback for logging critical startup errors
        import traceback
        with open("crash_report.log", "w") as f:
            f.write(f"A critical error occurred:\n{traceback.format_exc()}")
        # Optionally, show a simple, non-Kivy error message if possible
        print(f"A critical error occurred: {e}")
