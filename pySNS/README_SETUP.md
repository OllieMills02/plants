# Setup and Usage Guide

This guide will help you set up and run the water sensor monitoring system.

## Quick Start

### 1. Initialize Database and Add Data

Run the setup script to initialize the database and add users, plants, and sensors:

```bash
python setup.py
```

The setup script provides an interactive menu:
- **Option 1**: Add users (with Bark device keys for notifications)
- **Option 2**: Add plants (with moisture thresholds)
- **Option 3**: Add sensors (linked to plants)
- **Option 4**: View current setup
- **Option 5**: Exit and start monitoring

### 2. Start Monitoring

Once you've added users, plants, and sensors, start the monitoring service:

```bash
# Default: Check every 5 minutes
python monitor.py

# Custom interval (e.g., every 2 minutes)
python monitor.py --interval 120

# Run once for testing
python monitor.py --once
```

### 3. Stop Monitoring

Press `Ctrl+C` to stop the monitoring service gracefully.

## Detailed Workflow

### Step 1: Add Users

Users receive notifications when their plants need attention.

1. Run `python setup.py`
2. Choose option 1 (Add User)
3. Enter user name
4. Enter Bark device key (get this from the Bark app)

**Example:**
```
Enter user name: John
Enter Bark device key: edftgibxyHxYaZ8NVCqEEY
```

### Step 2: Add Plants

Plants define the moisture thresholds that trigger alerts.

1. Choose option 2 (Add Plant)
2. Enter plant name
3. Enter minimum moisture level (0-100%)
4. Enter maximum moisture level (0-100%)
5. Enter user ID(s) - comma-separated for multiple users

**Example:**
```
Enter plant name: Rose Bush
Enter minimum moisture level: 30
Enter maximum moisture level: 70
Enter user ID(s): 1,2
```

### Step 3: Add Sensors

Sensors monitor the actual moisture levels of your plants.

1. Choose option 3 (Add Sensor)
2. Enter sensor name
3. Enter sensor type:
   - `mock` - For testing (no hardware)
   - `capacitive` - Capacitive moisture sensor
   - `resistive` - Resistive moisture sensor
   - `analog` - Generic analog sensor
4. Enter GPIO pin number (0 for mock sensors)
5. Enter plant ID
6. Optionally set calibration values

**Example:**
```
Enter sensor name: Front Yard Sensor
Enter sensor type: mock
Enter GPIO pin number: 0
Enter plant ID: 1
Set calibration? (y/n): n
```

### Step 4: View Setup

Choose option 4 to see all users, plants, and sensors you've configured.

### Step 5: Start Monitoring

Choose option 5 to exit setup, then run:

```bash
python monitor.py
```

## Alternative: Using main.py

You can also use the original `main.py` script for a simpler workflow:

```bash
python main.py
```

This will:
1. Initialize the database
2. Prompt you to add users
3. Prompt you to add plants
4. Print database contents
5. Send a test notification

## Database Management

### View Database Statistics

```bash
python clear_db.py --stats
```

### Clear Database (WARNING: Deletes all data!)

```bash
# With confirmation prompt
python clear_db.py

# Without confirmation (use with caution!)
python clear_db.py --confirm
```

## Monitoring Service Options

### Run Continuously (Default)

```bash
python monitor.py
```

Checks sensors every 5 minutes (300 seconds) by default.

### Custom Check Interval

```bash
# Check every 2 minutes
python monitor.py --interval 120

# Check every 10 minutes
python monitor.py --interval 600
```

### Run Once (Testing)

```bash
python monitor.py --once
```

Runs a single monitoring cycle and exits. Useful for testing.

## Logs

The monitoring service logs to:
- **Console**: Real-time output
- **File**: `monitor.log` (in the project directory)

## Troubleshooting

### Database Not Initialized

If you get database errors, run:
```bash
python setup.py
```
This will create all necessary tables.

### No Sensors Found

Make sure you've:
1. Added at least one plant
2. Added at least one sensor linked to that plant
3. The sensor is marked as active

### Notifications Not Sending

1. Verify Bark device keys are correct
2. Check that users are associated with plants
3. Check the logs for error messages

### Service Won't Stop

The service should stop gracefully with `Ctrl+C`. If it doesn't:
1. Check the logs for errors
2. Try `kill -TERM <pid>` (find PID with `ps aux | grep monitor.py`)
3. As last resort: `kill -9 <pid>`

## Next Steps

1. **For Testing**: Use `mock` sensor type (no hardware needed)
2. **For Production**: Implement your sensor type (see `README_SENSORS.md`)
3. **For Raspberry Pi**: Set up as a systemd service (see `README_SENSORS.md`)

## Example Complete Workflow

```bash
# 1. Setup
python setup.py
# Add user: John, bark_id: abc123
# Add plant: Rose, min: 30, max: 70, user: 1
# Add sensor: Sensor1, type: mock, pin: 0, plant: 1
# Exit (option 5)

# 2. Start monitoring
python monitor.py

# 3. Stop monitoring (Ctrl+C)

# 4. Check logs
tail -f monitor.log
```

