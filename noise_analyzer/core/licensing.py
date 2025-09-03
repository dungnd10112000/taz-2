import os
import platform
import base64
import json
from datetime import datetime, timedelta

try:
    import winreg
except ImportError:
    winreg = None

# --- Encryption/Decryption ---
ENCRYPTION_KEY = "T3c0t3c-N01s3-@n4lyz3r-S3cr3t-K3y-2025"

def _xor_cipher(data: str, key: str) -> str:
    """Simple XOR cipher for data obfuscation."""
    return ''.join(chr(ord(c) ^ ord(k)) for c, k in zip(data, key * (len(data) // len(key) + 1)))

def _encrypt_data(payload: str) -> str:
    """Encrypts a string payload into a single base64 string."""
    if not payload:
        return ""
    encrypted = _xor_cipher(payload, ENCRYPTION_KEY)
    return base64.b64encode(encrypted.encode('utf-8')).decode('utf-8')

def _decrypt_data(encrypted_data: str) -> str:
    """Decrypts a base64 string back into its original payload."""
    if not encrypted_data:
        return ""
    try:
        decoded_b64 = base64.b64decode(encrypted_data.encode('utf-8')).decode('utf-8')
        return _xor_cipher(decoded_b64, ENCRYPTION_KEY)
    except Exception:
        return ""

# --- HWID File Management ---
def _get_appdata_dir(app_name="TecotecNoiseAnalyzer") -> str:
    """Returns the application's data directory in AppData."""
    if platform.system().lower() == 'windows':
        appdata = os.environ.get('APPDATA')
        if appdata:
            target_dir = os.path.join(appdata, app_name)
            os.makedirs(target_dir, exist_ok=True)
            return target_dir
    # Fallback for non-Windows or if APPDATA is not set
    return os.path.join(os.path.expanduser("~"), f".{app_name.lower()}")

def get_hwid_filepath() -> str:
    """Returns the absolute path to the allowed HWIDs file."""
    return os.path.join(_get_appdata_dir(), 'allowed_hwids.txt')

def get_machine_guid() -> str:
    """Returns the Windows MachineGuid (HWID) from the registry."""
    if platform.system().lower() != 'windows' or winreg is None:
        return ""
    try:
        key_path = r"SOFTWARE\Microsoft\Cryptography"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as key:
            value, _ = winreg.QueryValueEx(key, "MachineGuid")
            return str(value).strip()
    except Exception:
        return ""

# --- LicenseManager Class ---
class LicenseManager:
    """Handles flexible license validation from multiple sources."""
    def __init__(self, app_name="TecotecNoiseAnalyzer"):
        self.app_name = app_name
        self.license_sources = [
            self.check_hwid_file,
            self.check_trial_mode,
            # self.check_registry_key, # Placeholder for future implementation
            # self.check_network_license, # Placeholder for future implementation
        ]

    def validate_license(self) -> bool:
        """Checks all available license sources. Returns True if any are valid."""
        for source in self.license_sources:
            try:
                if source():
                    return True
            except Exception:
                continue # Ignore errors in one source and try the next
        return False

    # --- Source 1: HWID File ---
    def check_hwid_file(self) -> bool:
        """Validates the license based on the machine's HWID in the allowed list."""
        hwid_path = get_hwid_filepath()
        if not os.path.exists(hwid_path):
            return False
        
        with open(hwid_path, 'r', encoding='utf-8') as f:
            encrypted_content = f.read()
        
        decrypted_content = _decrypt_data(encrypted_content)
        allowed_hwids = [line for line in decrypted_content.split("\n") if line.strip()]
        
        current_hwid = get_machine_guid()
        return current_hwid in allowed_hwids

    # --- Source 2: Trial Mode ---
    def get_trial_file_path(self) -> str:
        """Returns the path to the encrypted trial data file."""
        return os.path.join(_get_appdata_dir(self.app_name), 'trial.dat')

    def check_trial_mode(self) -> bool:
        """Checks if the application is within a valid 30-day trial period."""
        trial_file = self.get_trial_file_path()
        trial_duration_days = 30

        if not os.path.exists(trial_file):
            # First run: create the trial file
            trial_data = {
                'start_date': datetime.now().isoformat(),
                'duration': trial_duration_days
            }
            encrypted_payload = _encrypt_data(json.dumps(trial_data))
            with open(trial_file, 'w', encoding='utf-8') as f:
                f.write(encrypted_payload)
            return True

        # Subsequent runs: validate the existing trial file
        try:
            with open(trial_file, 'r', encoding='utf-8') as f:
                encrypted_payload = f.read()
            
            decrypted_payload = _decrypt_data(encrypted_payload)
            trial_data = json.loads(decrypted_payload)
            
            start_date = datetime.fromisoformat(trial_data['start_date'])
            duration = timedelta(days=trial_data.get('duration', trial_duration_days))
            
            return datetime.now() < start_date + duration
        except Exception:
            # If trial file is corrupt or invalid, trial is considered void
            return False

    # --- Placeholder Sources ---
    def check_registry_key(self) -> bool:
        """Placeholder for checking a license key in the Windows Registry."""
        # Future implementation would go here
        return False

    def check_network_license(self) -> bool:
        """Placeholder for checking a license from a network server."""
        # Future implementation would go here
        return False
