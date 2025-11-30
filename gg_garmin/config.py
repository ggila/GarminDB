"""Configuration manager for Garmin Connect."""

import os
import sys
import json
import platform
import subprocess


class ConfigException(Exception):
    """Something unexpected happened while handling the configuration."""


class GarminConfig:
    """Manages Garmin Connect configuration."""

    def __init__(self, config_path=None):
        """Initialize config manager."""
        self.homedir = os.path.expanduser('~')
        self.config_dir = config_path or os.path.join(self.homedir, '.GarminDb')

        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir)

        self.config_file = os.path.join(self.config_dir, 'GarminConnectConfig.json')
        self.config = self._load_config()

    def _load_config(self):
        """Load configuration from JSON file."""
        if not os.path.exists(self.config_file):
            # Create default config
            default_config = {
                "credentials": {
                    "user": os.environ.get("GARMIN_USER", ""),
                    "password": os.environ.get("GARMIN_PASSWORD", ""),
                    "secure_password": False,
                    "password_file": None
                },
                "garmin": {
                    "domain": "garmin.com"
                }
            }

            print(f"Config file not found. Creating default at: {self.config_file}")
            print("Please set GARMIN_USER and GARMIN_PASSWORD environment variables,")
            print("or edit the config file to add your Garmin Connect credentials.")

            with open(self.config_file, 'w') as f:
                json.dump(default_config, f, indent=4)

            return default_config

        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config from {self.config_file}: {e}")
            sys.exit(1)

    def get_session_file(self):
        """Return the path to the session file."""
        return os.path.join(self.config_dir, 'garth_session')

    def get_user(self):
        """Return the Garmin Connect username."""
        creds = self.config.get('credentials', {})
        return creds.get('user', '')

    def get_password(self):
        """Return the Garmin Connect password."""
        creds = self.config.get('credentials', {})

        if creds.get('secure_password', False):
            return self._get_secure_password()

        password_file = creds.get('password_file')
        if password_file:
            return self._get_password_from_file(password_file)

        return creds.get('password', '')

    def _get_secure_password(self):
        """Get password from secure storage (macOS Keychain)."""
        system = platform.system()
        if system == 'Darwin':
            domain = 'sso.garmin.com'
            try:
                password = subprocess.check_output(
                    ["security", "find-internet-password", "-s", domain, "-w"],
                    stderr=subprocess.DEVNULL
                )
                if password:
                    return password.decode().strip()
            except Exception:
                pass
            raise ConfigException(
                f'Secure password was specified but no "Internet Password" entry '
                f'was found in the Login Keychain for https://{domain}'
            )
        raise ConfigException('Secure password is only supported on macOS')

    def _get_password_from_file(self, password_file):
        """Read password from a file."""
        try:
            with open(os.path.expanduser(password_file), 'r') as f:
                return f.read().strip()
        except Exception as e:
            raise ConfigException(f'Failed to read password from {password_file}: {e}')

    def get_garmin_base_domain(self):
        """Return the Garmin base domain."""
        garmin = self.config.get('garmin', {})
        return garmin.get('domain', 'garmin.com')
