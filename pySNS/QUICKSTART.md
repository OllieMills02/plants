# Quick Start Guide

## Complete Workflow: Setup → Monitor

### Step 1: Setup Database and Add Data

```bash
python setup.py
```

Interactive menu:
1. **Add User** - Enter name and Bark device key
2. **Add Plant** - Enter name, moisture thresholds, and associated user IDs
3. **Add Sensor** - Enter name, type, GPIO pin, and plant ID
4. **Show Current Setup** - View all configured items
5. **Exit and Start Monitoring** - Exit setup

### Step 2: Start Monitoring

```bash
# Default: Check every 5 minutes
python monitor.py

# Custom interval (e.g., every 2 minutes)
python monitor.py --interval 120

# Run once for testing
python monitor.py --once
```

### Step 3: Stop Monitoring

Press `Ctrl+C` to stop gracefully.

## Example Session

```bash
# 1. Setup
$ python setup.py
============================================================
WATER SENSOR MONITORING - SETUP
============================================================

✓ Database tables created

============================================================
SETUP MENU
============================================================
1. Add User
2. Add Plant
3. Add Sensor
4. Show Current Setup
5. Exit and Start Monitoring
============================================================

Enter choice (1-5): 1
Enter user name: John
Enter Bark device key: abc123xyz
✓ User created: John (ID: 1)

Enter choice (1-5): 2
Enter plant name: Rose Bush
Enter minimum moisture level: 30
Enter maximum moisture level: 70
Enter user ID(s): 1
✓ Plant created: Rose Bush (ID: 1)

Enter choice (1-5): 3
Enter sensor name: Front Yard Sensor
Enter sensor type: mock
Enter GPIO pin number: 0
Enter plant ID: 1
Set calibration? (y/n): n
✓ Sensor created: Front Yard Sensor (ID: 1)

Enter choice (1-5): 5

# 2. Start Monitoring
$ python monitor.py
============================================================
Water Sensor Monitoring Service Starting
============================================================
Check interval: 300 seconds (5.0 minutes)
Database initialized
Starting monitoring cycle...
```

## Alternative: Using main.py

For a simpler, sequential workflow:

```bash
python main.py
```

This will:
1. Initialize database
2. Prompt to add users (type 'done' when finished)
3. Prompt to add plants (type 'done' when finished)
4. Show database contents
5. Send test notification

## Database Management

```bash
# View statistics
python clear_db.py --stats

# Clear database (with confirmation)
python clear_db.py
```

## Need Help?

- See `README_SETUP.md` for detailed instructions
- See `README_SENSORS.md` for sensor implementation guide

