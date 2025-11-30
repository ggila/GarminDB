# GG Garmin

A standalone script to get Garmin activities and health data from Garmin Connect for any date.

## Features

This script fetches:
- **Activities**: All activities from today with details (duration, distance, calories, heart rate, steps)
- **Daily Summary**: Steps, distance, calories, floors climbed, intensity minutes, heart rate stats, stress levels
- **Sleep Data**: Last night's sleep including deep/light/REM sleep, sleep score, SpO2, respiration
- **Weight**: Today's weight measurements including BMI, body fat, muscle mass
- **Resting Heart Rate**: Today's RHR
- **Hydration**: Water intake and goals

## Installation

1. Install the required dependency:

```bash
pip install -r requirements.txt
```

Or install directly:

```bash
pip install garth
```

2. Configure your Garmin credentials:

You have several options to configure your credentials:

**Option 1: Environment Variables (Recommended)**

Set the following environment variables:
```bash
export GARMIN_USER="your_email@example.com"
export GARMIN_PASSWORD="your_password"
```

**Option 2: Config File**

The first time you run the script, it will create a config file at `~/.GarminDb/GarminConnectConfig.json`. Edit this file to add your Garmin Connect username and password:

```json
{
    "credentials": {
        "user": "your_email@example.com",
        "password": "your_password",
        "secure_password": false,
        "password_file": null
    },
    "garmin": {
        "domain": "garmin.com"
    }
}
```

### Additional Security Options

Instead of storing your password in plain text, you can also:

**Use macOS Keychain (macOS only)**

1. Add your password to Keychain:
   - Open Keychain Access
   - Create a new "Internet Password" entry for `sso.garmin.com`
   - Set the password to your Garmin password

2. Update config:
```json
{
    "credentials": {
        "user": "your_email@example.com",
        "secure_password": true
    }
}
```

**Use a password file**

1. Create a file with your password (one line, no extra whitespace)
2. Update config:
```json
{
    "credentials": {
        "user": "your_email@example.com",
        "password_file": "~/.garmin_password"
    }
}
```

## Usage

```bash
# Get today's data (default)
./get_data.py

# Get data for a specific date (DD-MM format uses current year)
./get_data.py 29-11           # November 29th of current year
./get_data.py 15-03           # March 15th of current year

# Get data for a specific date with year (DD-MM-YYYY)
./get_data.py 29-11-2024      # November 29th, 2024
./get_data.py 01-01-2023      # January 1st, 2023

# JSON output (for parsing/automation)
./get_data.py 29-11 --json

# Use a custom config directory
./get_data.py --config-path /path/to/config

# Get help
./get_data.py --help
```

## Example Output

```
============================================================
GARMIN DATA FOR TODAY
============================================================

User: John Doe (john_doe)

📱 ACTIVITIES
------------------------------------------------------------

  1. Morning Run (running)
     Start: 2024-11-29 07:30:00
     Duration: 0h 45m 30s
     Distance: 7.50 km
     Calories: 450
     Avg HR: 145 bpm
     Steps: 8500


📊 DAILY SUMMARY
------------------------------------------------------------
  Steps: 12,500
  Distance: 9.20 km
  Total Calories: 2,100
  Active Calories: 800
  Floors Climbed: 15
  Moderate Intensity: 45 min
  Resting HR: 58 bpm

😴 SLEEP DATA
------------------------------------------------------------
  Sleep Start: 2024-11-28 23:15:00
  Sleep End: 2024-11-29 06:45:00
  Total Sleep: 7h 30m 0s
  Deep Sleep: 1h 45m 0s
  Light Sleep: 4h 15m 0s
  REM Sleep: 1h 30m 0s
  Sleep Score: 85
  Average SpO2: 96%

⚖️  WEIGHT DATA
------------------------------------------------------------
  Weight: 75.2 kg
  BMI: 22.5
  Body Fat: 15.2%

❤️  RESTING HEART RATE
------------------------------------------------------------
  RHR: 58 bpm

💧 HYDRATION
------------------------------------------------------------
  Total Intake: 1500 ml
  Goal: 2000 ml
  Progress: 75%

============================================================
```

## Files

- `get_data.py` - Main script
- `config.py` - Configuration manager
- `download.py` - Garmin Connect download module
- `requirements.txt` - Python dependencies
- `README.md` - This file

## Notes

- The script uses the Garth library to communicate with Garmin Connect
- Session tokens are cached in `~/.GarminDb/garth_session` to avoid logging in every time
- All data fetching uses official Garmin Connect API endpoints
- The script is completely standalone and doesn't depend on the parent GarminDB repository

## Troubleshooting

**Login fails:**
- Verify your credentials in the config file
- Check if you can login at connect.garmin.com
- Delete the session file (`~/.GarminDb/garth_session`) and try again

**No data returned:**
- Some data (like weight, hydration) may not be available if you haven't logged it
- Sleep data is from the previous night
- Make sure you've synced your Garmin device

**Import errors:**
- Make sure you've installed the requirements: `pip install -r requirements.txt`
