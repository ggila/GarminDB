"""Download health data from Garmin Connect."""

import os
import sys
import logging
from garth import Client as GarthClient
from garth.exc import GarthHTTPError, GarthException


logger = logging.getLogger(__name__)
logger.addHandler(logging.StreamHandler(stream=sys.stdout))
root_logger = logging.getLogger()


class Download:
    """Class for downloading health data from Garmin Connect."""

    # API endpoints
    garmin_connect_user_profile_url = "/userprofile-service/userprofile"
    garmin_connect_wellness_url = "/wellness-service/wellness"
    garmin_connect_sleep_daily_url = garmin_connect_wellness_url + "/dailySleepData"
    garmin_connect_rhr = "/userstats-service/wellness/daily"
    garmin_connect_weight_url = "/weight-service/weight/dateRange"
    garmin_connect_activity_search_url = "/activitylist-service/activities/search/activities"
    garmin_connect_usersummary_url = "/usersummary-service/usersummary"
    garmin_connect_daily_summary_url = garmin_connect_usersummary_url + "/daily"
    garmin_connect_daily_hydration_url = garmin_connect_usersummary_url + "/hydration/allData"

    def __init__(self, config):
        """Create a new Download instance."""
        self.config = config
        self.garth_session_file = self.config.get_session_file()
        self.garth = GarthClient()
        self.garth.configure(domain=self.config.get_garmin_base_domain())
        self.display_name = None
        self.full_name = None

    def _resume_session(self):
        """Resume existing Garth session from file."""
        if os.path.isfile(self.garth_session_file):
            root_logger.info(f"Loading session from {self.garth_session_file}")
            with open(self.garth_session_file, "r", encoding="utf-8") as file:
                self.garth.loads(file.read())
                return True
        else:
            root_logger.info(f"Session file {self.garth_session_file} not found")
        return False

    def _save_session(self):
        """Save Garth session to file."""
        root_logger.info(f"Saving session to {self.garth_session_file}")
        with open(self.garth_session_file, "w", encoding="utf-8") as file:
            file.write(self.garth.dumps())

    def _login(self):
        """Login to Garmin Connect."""
        username = self.config.get_user()
        password = self.config.get_password()

        if not username or not password:
            print("Missing config: need username and password.")
            print(f"Edit {self.config.config_file}")
            return False

        logger.debug(f"Logging in as {username}")
        try:
            self.garth.login(username, password)
            self._save_session()
            return True
        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False

    def login(self):
        """Login to Garmin Connect, resuming session if possible."""
        if not self._resume_session():
            if not self._login():
                return False

        try:
            # Verify session is valid
            profile = self.garth.profile
            self.display_name = profile['displayName']
            self.full_name = profile['fullName']
            root_logger.info(f"Logged in as: {self.full_name} ({self.display_name})")
            return True
        except GarthException:
            # Session expired, try logging in again
            return self._login()

    def get_activity_summaries(self, start=0, count=50):
        """Get activity summaries."""
        root_logger.info("Getting activity summaries")
        params = {
            'start': str(start),
            "limit": str(count)
        }
        try:
            return self.garth.connectapi(
                self.garmin_connect_activity_search_url,
                params=params
            )
        except GarthHTTPError as e:
            root_logger.error(f"Exception getting activity summary: {e}")
            return None

    def get_daily_summary(self, date, display_name=None):
        """Get daily summary for a specific date."""
        if display_name is None:
            display_name = self.display_name

        date_str = date.strftime('%Y-%m-%d')
        params = {
            'calendarDate': date_str,
            '_': str(int(date.timestamp() * 1000))
        }
        url = f'{self.garmin_connect_daily_summary_url}/{display_name}'

        try:
            return self.garth.connectapi(url, params=params)
        except GarthHTTPError as e:
            root_logger.error(f"Exception getting daily summary: {e}")
            return None

    def get_sleep_data(self, date, display_name=None):
        """Get sleep data for a specific date."""
        if display_name is None:
            display_name = self.display_name

        params = {
            'date': date.strftime("%Y-%m-%d"),
            'nonSleepBufferMinutes': 60
        }
        url = f'{self.garmin_connect_sleep_daily_url}/{display_name}'

        try:
            return self.garth.connectapi(url, params=params)
        except GarthHTTPError as e:
            root_logger.error(f"Exception getting sleep data: {e}")
            return None

    def get_weight_data(self, date):
        """Get weight data for a specific date."""
        date_str = date.strftime('%Y-%m-%d')
        params = {
            'startDate': date_str,
            'endDate': date_str,
            '_': str(int(date.timestamp() * 1000))
        }

        try:
            return self.garth.connectapi(self.garmin_connect_weight_url, params=params)
        except GarthHTTPError as e:
            root_logger.error(f"Exception getting weight data: {e}")
            return None

    def get_rhr_data(self, date, display_name=None):
        """Get resting heart rate for a specific date."""
        if display_name is None:
            display_name = self.display_name

        date_str = date.strftime('%Y-%m-%d')
        params = {
            'fromDate': date_str,
            'untilDate': date_str,
            'metricId': 60
        }
        url = f'{self.garmin_connect_rhr}/{display_name}'

        try:
            return self.garth.connectapi(url, params=params)
        except GarthHTTPError as e:
            root_logger.error(f"Exception getting RHR data: {e}")
            return None

    def get_hydration_data(self, date):
        """Get hydration data for a specific date."""
        date_str = date.strftime('%Y-%m-%d')
        url = f'{self.garmin_connect_daily_hydration_url}/{date_str}'

        try:
            return self.garth.connectapi(url)
        except GarthHTTPError as e:
            root_logger.error(f"Exception getting hydration data: {e}")
            return None
