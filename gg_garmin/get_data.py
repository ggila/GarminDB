#!/usr/bin/env python3
"""
Get today's Garmin activities and health data.

This script connects to Garmin Connect and retrieves:
- Today's activities
- Daily summary (steps, calories, distance, etc.)
- Sleep data
- Weight measurements
- Resting heart rate
- Hydration data
"""

import sys
import json
import datetime
import logging

from config import GarminConfig
from download import Download


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_today_activities(download, target_date=None, count=50):
    """Get activities for the specified date."""
    if target_date is None:
        target_date = datetime.date.today()

    print("Fetching activities...")
    activities = download.get_activity_summaries(0, count)

    if not activities:
        return []

    target_activities = []

    for activity in activities:
        # Parse the activity start time
        start_time = activity.get('startTimeLocal')
        if start_time:
            # Format: "2024-11-29 10:30:00"
            activity_date = datetime.datetime.strptime(
                start_time, "%Y-%m-%d %H:%M:%S"
            ).date()

            if activity_date == target_date:
                target_activities.append({
                    'id': activity.get('activityId'),
                    'name': activity.get('activityName', 'Unnamed Activity'),
                    'type': activity.get('activityType', {}).get('typeKey', 'unknown'),
                    'start_time': start_time,
                    'duration': activity.get('duration'),
                    'distance': activity.get('distance'),
                    'calories': activity.get('calories'),
                    'average_hr': activity.get('averageHR'),
                    'max_hr': activity.get('maxHR'),
                    'steps': activity.get('steps')
                })

    return target_activities


def get_today_summary(download, target_date=None):
    """Get daily summary for the specified date."""
    if target_date is None:
        target_date = datetime.date.today()

    print("Fetching daily summary...")
    # Convert date to datetime for the API call
    target_datetime = datetime.datetime.combine(target_date, datetime.time())
    data = download.get_daily_summary(target_datetime)

    if not data:
        return None

    # Extract key metrics
    summary = {
        'date': target_date.strftime('%Y-%m-%d'),
        'steps': data.get('totalSteps'),
        'distance_meters': data.get('totalDistanceMeters'),
        'calories': data.get('totalKilocalories'),
        'active_calories': data.get('activeKilocalories'),
        'moderate_intensity_minutes': data.get('moderateIntensityMinutes'),
        'vigorous_intensity_minutes': data.get('vigorousIntensityMinutes'),
        'floors_climbed': data.get('floorsAscended'),
        'min_heart_rate': data.get('minHeartRate'),
        'max_heart_rate': data.get('maxHeartRate'),
        'resting_heart_rate': data.get('restingHeartRate'),
        'average_stress_level': data.get('averageStressLevel'),
        'max_stress_level': data.get('maxStressLevel'),
        'stress_duration': data.get('stressDuration'),
        'rest_stress_duration': data.get('restStressDuration'),
        'activity_stress_duration': data.get('activityStressDuration'),
        'low_stress_duration': data.get('lowStressDuration'),
        'medium_stress_duration': data.get('mediumStressDuration'),
        'high_stress_duration': data.get('highStressDuration')
    }

    return summary


def get_today_sleep(download, target_date=None):
    """Get sleep data for the specified date."""
    if target_date is None:
        target_date = datetime.date.today()

    print("Fetching sleep data...")
    target_datetime = datetime.datetime.combine(target_date, datetime.time())
    data = download.get_sleep_data(target_datetime)

    if not data or 'dailySleepDTO' not in data:
        return None

    sleep_dto = data['dailySleepDTO']
    sleep_data = {
        'date': target_date.strftime('%Y-%m-%d'),
        'sleep_start': sleep_dto.get('sleepStartTimestampLocal'),
        'sleep_end': sleep_dto.get('sleepEndTimestampLocal'),
        'total_sleep_seconds': sleep_dto.get('sleepTimeSeconds'),
        'deep_sleep_seconds': sleep_dto.get('deepSleepSeconds'),
        'light_sleep_seconds': sleep_dto.get('lightSleepSeconds'),
        'rem_sleep_seconds': sleep_dto.get('remSleepSeconds'),
        'awake_seconds': sleep_dto.get('awakeSleepSeconds'),
        'sleep_score': sleep_dto.get('sleepScores', {}).get('overall', {}).get('value'),
        'average_spo2': sleep_dto.get('averageSpO2Value'),
        'lowest_spo2': sleep_dto.get('lowestSpO2Value'),
        'average_respiration': sleep_dto.get('averageRespirationValue'),
        'lowest_respiration': sleep_dto.get('lowestRespirationValue')
    }

    return sleep_data


def get_today_weight(download, target_date=None):
    """Get weight data for the specified date."""
    if target_date is None:
        target_date = datetime.date.today()

    print("Fetching weight data...")
    target_datetime = datetime.datetime.combine(target_date, datetime.time())
    data = download.get_weight_data(target_datetime)

    if not data or 'dateWeightList' not in data:
        return None

    weight_list = data['dateWeightList']
    if not weight_list:
        return None

    # Get all weight entries for today
    weights = []
    for entry in weight_list:
        weights.append({
            'date': entry.get('calendarDate'),
            'weight_kg': entry.get('weight') / 1000 if entry.get('weight') else None,
            'bmi': entry.get('bmi'),
            'body_fat': entry.get('bodyFat'),
            'body_water': entry.get('bodyWater'),
            'bone_mass': entry.get('boneMass'),
            'muscle_mass': entry.get('muscleMass')
        })

    return weights if weights else None


def get_today_rhr(download, target_date=None):
    """Get resting heart rate for the specified date."""
    if target_date is None:
        target_date = datetime.date.today()

    print("Fetching resting heart rate...")
    target_datetime = datetime.datetime.combine(target_date, datetime.time())
    data = download.get_rhr_data(target_datetime)

    if not data or 'allMetrics' not in data:
        return None

    all_metrics = data['allMetrics']
    if not all_metrics or 'metricsMap' not in all_metrics:
        return None

    metrics_map = all_metrics['metricsMap']
    if 'WELLNESS_RESTING_HEART_RATE' in metrics_map:
        rhr_data = metrics_map['WELLNESS_RESTING_HEART_RATE']
        if rhr_data:
            return {
                'date': target_date.strftime('%Y-%m-%d'),
                'resting_heart_rate': rhr_data[0].get('value') if rhr_data else None
            }

    return None


def get_today_hydration(download, target_date=None):
    """Get hydration data for the specified date."""
    if target_date is None:
        target_date = datetime.date.today()

    print("Fetching hydration data...")
    target_datetime = datetime.datetime.combine(target_date, datetime.time())
    data = download.get_hydration_data(target_datetime)

    if not data:
        return None

    hydration = {
        'date': target_date.strftime('%Y-%m-%d'),
        'total_intake_ml': data.get('valueInML'),
        'goal_ml': data.get('userDailyDrinkGoalInML'),
        'sweat_loss_ml': data.get('sweatLossInML')
    }

    return hydration


def format_duration(seconds):
    """Format duration in seconds to human-readable format."""
    if seconds is None:
        return "N/A"
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hours}h {minutes}m {secs}s"


def print_pretty(data):
    """Pretty print the data."""
    print("\n" + "="*60)
    print(f"GARMIN DATA FOR {data.get('date', 'UNKNOWN DATE')}")
    print("="*60)

    # User info
    if data.get('user'):
        user = data['user']
        print(f"\nUser: {user.get('full_name')} ({user.get('display_name')})")

    # Activities
    print("\n📱 ACTIVITIES")
    print("-" * 60)
    if data.get('activities'):
        for i, activity in enumerate(data['activities'], 1):
            print(f"\n  {i}. {activity['name']} ({activity['type']})")
            print(f"     Start: {activity['start_time']}")
            if activity['duration']:
                print(f"     Duration: {format_duration(activity['duration'])}")
            if activity['distance']:
                print(f"     Distance: {activity['distance']/1000:.2f} km")
            if activity['calories']:
                print(f"     Calories: {activity['calories']}")
            if activity['average_hr']:
                print(f"     Avg HR: {activity['average_hr']} bpm")
            if activity['steps']:
                print(f"     Steps: {activity['steps']}")
    else:
        print("  No activities recorded today")

    # Daily Summary
    print("\n\n📊 DAILY SUMMARY")
    print("-" * 60)
    if data.get('summary'):
        summary = data['summary']
        if summary.get('steps'):
            print(f"  Steps: {summary['steps']:,}")
        if summary.get('distance_meters'):
            print(f"  Distance: {summary['distance_meters']/1000:.2f} km")
        if summary.get('calories'):
            print(f"  Total Calories: {summary['calories']}")
        if summary.get('active_calories'):
            print(f"  Active Calories: {summary['active_calories']}")
        if summary.get('floors_climbed'):
            print(f"  Floors Climbed: {summary['floors_climbed']}")
        if summary.get('moderate_intensity_minutes'):
            print(f"  Moderate Intensity: {summary['moderate_intensity_minutes']} min")
        if summary.get('vigorous_intensity_minutes'):
            print(f"  Vigorous Intensity: {summary['vigorous_intensity_minutes']} min")
        if summary.get('resting_heart_rate'):
            print(f"  Resting HR: {summary['resting_heart_rate']} bpm")
        if summary.get('min_heart_rate'):
            print(f"  Min HR: {summary['min_heart_rate']} bpm")
        if summary.get('max_heart_rate'):
            print(f"  Max HR: {summary['max_heart_rate']} bpm")
        if summary.get('average_stress_level') is not None:
            print(f"  Average Stress: {summary['average_stress_level']}")
    else:
        print("  No daily summary available")

    # Sleep
    print("\n\n😴 SLEEP DATA")
    print("-" * 60)
    if data.get('sleep'):
        sleep = data['sleep']
        if sleep.get('sleep_start'):
            print(f"  Sleep Start: {sleep['sleep_start']}")
        if sleep.get('sleep_end'):
            print(f"  Sleep End: {sleep['sleep_end']}")
        if sleep.get('total_sleep_seconds'):
            print(f"  Total Sleep: {format_duration(sleep['total_sleep_seconds'])}")
        if sleep.get('deep_sleep_seconds'):
            print(f"  Deep Sleep: {format_duration(sleep['deep_sleep_seconds'])}")
        if sleep.get('light_sleep_seconds'):
            print(f"  Light Sleep: {format_duration(sleep['light_sleep_seconds'])}")
        if sleep.get('rem_sleep_seconds'):
            print(f"  REM Sleep: {format_duration(sleep['rem_sleep_seconds'])}")
        if sleep.get('awake_seconds'):
            print(f"  Awake: {format_duration(sleep['awake_seconds'])}")
        if sleep.get('sleep_score'):
            print(f"  Sleep Score: {sleep['sleep_score']}")
        if sleep.get('average_spo2'):
            print(f"  Average SpO2: {sleep['average_spo2']}%")
    else:
        print("  No sleep data available")

    # Weight
    print("\n\n⚖️  WEIGHT DATA")
    print("-" * 60)
    if data.get('weight'):
        for entry in data['weight']:
            if entry.get('weight_kg'):
                print(f"  Weight: {entry['weight_kg']:.1f} kg")
            if entry.get('bmi'):
                print(f"  BMI: {entry['bmi']:.1f}")
            if entry.get('body_fat'):
                print(f"  Body Fat: {entry['body_fat']:.1f}%")
            if entry.get('muscle_mass'):
                print(f"  Muscle Mass: {entry['muscle_mass']/1000:.1f} kg")
    else:
        print("  No weight data available")

    # Resting Heart Rate
    print("\n\n❤️  RESTING HEART RATE")
    print("-" * 60)
    if data.get('rhr') and data['rhr'].get('resting_heart_rate'):
        print(f"  RHR: {data['rhr']['resting_heart_rate']} bpm")
    else:
        print("  No RHR data available")

    # Hydration
    print("\n\n💧 HYDRATION")
    print("-" * 60)
    if data.get('hydration'):
        hydration = data['hydration']
        if hydration.get('total_intake_ml'):
            print(f"  Total Intake: {hydration['total_intake_ml']} ml")
        if hydration.get('goal_ml'):
            print(f"  Goal: {hydration['goal_ml']} ml")
            if hydration.get('total_intake_ml'):
                percent = (hydration['total_intake_ml'] / hydration['goal_ml']) * 100
                print(f"  Progress: {percent:.0f}%")
    else:
        print("  No hydration data available")

    print("\n" + "="*60 + "\n")


def parse_date_argument(date_str):
    """
    Parse date argument in format DD-MM-YYYY or DD-MM.

    Args:
        date_str: Date string in format DD-MM-YYYY or DD-MM

    Returns:
        datetime.date object

    Raises:
        ValueError: If date format is invalid
    """
    if not date_str:
        return datetime.date.today()

    parts = date_str.split('-')

    if len(parts) == 2:
        # DD-MM format, use current year
        day, month = parts
        year = datetime.date.today().year
    elif len(parts) == 3:
        # DD-MM-YYYY format
        day, month, year = parts
    else:
        raise ValueError(
            f"Invalid date format: '{date_str}'. "
            "Expected DD-MM-YYYY or DD-MM"
        )

    try:
        day = int(day)
        month = int(month)
        year = int(year)

        # Create and validate the date
        date = datetime.date(year, month, day)
        return date
    except ValueError as e:
        raise ValueError(
            f"Invalid date: '{date_str}'. "
            f"Error: {e}"
        )


def main():
    """Main function."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Get Garmin activities and health data for a specific date',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Date format examples:
  (no argument)    - Get today's data
  29-11           - Get data for November 29th of current year
  29-11-2024      - Get data for November 29th, 2024
        """
    )
    parser.add_argument(
        'date',
        nargs='?',
        type=str,
        help='Date in format DD-MM-YYYY or DD-MM (default: today)'
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Output as JSON instead of pretty print'
    )
    parser.add_argument(
        '--config-path',
        type=str,
        help='Path to config directory (default: ~/.GarminDb)'
    )
    args = parser.parse_args()

    try:
        # Parse the date argument
        try:
            target_date = parse_date_argument(args.date)
        except ValueError as e:
            print(f"Error: {e}")
            return 1

        # Initialize config and download
        print("Initializing Garmin Connect connection...")
        config = GarminConfig(args.config_path)
        download = Download(config)

        # Login
        print("Logging in to Garmin Connect...")
        if not download.login():
            print("\nFailed to login!")
            print("Please check your credentials in:")
            print(f"  {config.config_file}")
            sys.exit(1)

        print(f"Logged in as: {download.full_name} ({download.display_name})")
        print(f"Fetching data for: {target_date.strftime('%Y-%m-%d')}\n")

        # Collect all data
        data = {
            'date': target_date.strftime('%Y-%m-%d'),
            'user': {
                'display_name': download.display_name,
                'full_name': download.full_name
            },
            'activities': get_today_activities(download, target_date=target_date),
            'summary': get_today_summary(download, target_date=target_date),
            'sleep': get_today_sleep(download, target_date=target_date),
            'weight': get_today_weight(download, target_date=target_date),
            'rhr': get_today_rhr(download, target_date=target_date),
            'hydration': get_today_hydration(download, target_date=target_date)
        }

        # Output
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            print_pretty(data)

        return 0

    except KeyboardInterrupt:
        print("\nCancelled by user")
        return 1
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
