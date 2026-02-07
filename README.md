# Smart Traffic Light

A smart and complete MS-level Agentic AI project implementing an autonomous traffic signal controller that uses camera-based vehicle detection to adaptively manage traffic flow at a four-way intersection even in emergency sitations.

## Team Members

**Eligible Individuals:**
- [Pranav Joshi] - [pranavjoshixavierite@gmail.com]
- [Ananya Singh] - [ananyasingh180600@gmail.com]
- [Ayush Sharma] - [as21108@nyu.edu]
- [Aryan Yadav] - [ay3140@nyu.edu]

## Project Overview

This project implements an **autonomous agent** that runs a closed **Perception → Decision → Action** loop:

1. **Perceive**: Uses a virtual camera to detect vehicles near stop lines
2. **Analyze**: Counts vehicles in each direction using classical computer vision
3. **Decide**: Chooses which signal phase to activate and for how long
4. **Act**: Switches traffic signals accordingly
5. **Repeat**: Continuously monitors and adapts

## Features

- **Real-time Simulation**: Pygame-based visualization of a four-way intersection
- **Vision-Based Detection**: Classical CV (thresholding, morphology, contours) - no deep learning
- **Two Controllers**:
  - **Fixed-Time Controller**: Alternates phases with constant durations
  - **Agentic Adaptive Controller**: Adapts green time based on vehicle density
- **Ambulance Priority System**: 🚑 Emergency vehicles receive immediate green light priority
  - Ambulances shown in bright red with white stripes
  - Automatic signal override when ambulance detected
  - Visual HUD alerts for emergency vehicle presence
- **Comprehensive Metrics**: Tracks waiting time, queue length, and throughput
- **Evaluation Tools**: Compare controllers and generate comparison plots
- **Auto-Generated Figures**: System architecture and agent loop diagrams

## System Requirements

- Python 3.10 or higher
- Windows, macOS, or Linux

## Installation

### Setup Instructions from Scratch

1. **Clone or download this repository**

2. **Install dependencies**:
   
   **For Python 3.10-3.13:**
   ```bash
   pip install -r requirements.txt
   ```

   **For Python 3.14+ (pygame compatibility):**
   ```bash
   pip install pygame-ce opencv-python numpy pandas matplotlib
   ```

   This will install:
   - `pygame` or `pygame-ce` - Simulation rendering (pygame-ce is required for Python 3.14+)
   - `opencv-python` - Computer vision processing
   - `numpy` - Numerical operations
   - `pandas` - Data handling
   - `matplotlib` - Plotting

3. **Verify installation**:
   
   For Python 3.10-3.13:
   ```bash
   python -c "import pygame, cv2, numpy, pandas, matplotlib; print('All dependencies installed!')"
   ```
   
   For Python 3.14+:
   ```bash
   python -c "import pygame_ce as pygame, cv2, numpy, pandas, matplotlib; print('All dependencies installed!')"
   ```

## Quick Start

### Basic Usage

**Run with default settings (Agentic Controller):**
```bash
python src/main.py
```

**Or using module syntax:**
```bash
python -m src.main
```

### Run Simulation with Agentic Controller

```bash
python src/main.py --controller agentic
```

The agentic controller uses vision-based vehicle detection to adaptively control signal timing based on real-time traffic density.

### Run Simulation with Fixed-Time Controller

```bash
python src/main.py --controller fixed
```

The fixed-time controller uses predetermined signal durations (10 seconds per phase).

### Run for a Specific Duration

```bash
python src/main.py --controller agentic --duration 60
```

This runs the simulation for 60 seconds and then automatically exits with a performance summary.

## Usage Guide

### Simulation Controls

- **ESC**: Exit simulation
- **S**: Save screenshot with detection overlay to `assets_out/camera_detection.png`

### Command-Line Options

#### Main Simulation (`src.main`)

```bash
python -m src.main [OPTIONS]

Options:
  --controller {fixed,agentic}  Controller type (default: agentic)
  --duration FLOAT              Simulation duration in seconds (default: infinite)
```

#### Evaluation (`src.metrics.evaluate`)

Run multiple episodes to compare controllers:

```bash
python -m src.metrics.evaluate --episodes 3 --duration 60 --out assets_out/summary.json
```

Options:
- `--episodes N`: Number of episodes per controller (default: 5)
- `--duration FLOAT`: Duration of each episode in seconds (default: 60.0)
- `--out PATH`: Output JSON file path (default: assets_out/summary.json)

#### Generate Plots (`src.metrics.plots`)

Generate comparison plots from logged metrics:

```bash
python -m src.metrics.plots
```

This creates:
- `assets_out/waiting_time_comparison.png`
- `assets_out/queue_length_comparison.png`
- `assets_out/time_series_comparison.png`

## Project Structure

```
agentic-ai-course-project/
├── README.md                 # This file
├── requirements.txt            # Python dependencies
├── .gitignore                 # Git ignore rules
│
├── src/                       # Source code
│   ├── main.py               # Main entry point
│   ├── config.py             # Configuration constants
│   │
│   ├── sim/                   # Simulation components
│   │   ├── env.py            # Environment and main loop
│   │   ├── vehicle.py        # Vehicle class
│   │   ├── signal.py         # Traffic signal state
│   │   └── spawner.py        # Vehicle spawning
│   │
│   ├── perception/            # Vision-based perception
│   │   └── vision.py         # Vehicle detection (ROI, thresholding, contours)
│   │
│   ├── agent/                 # Controllers
│   │   ├── base.py           # Base controller interface
│   │   ├── fixed_time.py     # Fixed-time controller
│   │   └── adaptive_agentic.py  # Agentic adaptive controller
│   │
│   └── metrics/               # Metrics and evaluation
│       ├── logger.py          # CSV logging
│       ├── plots.py           # Plot generation
│       └── evaluate.py        # Multi-episode evaluation
│
└── assets_out/                # Generated outputs
    ├── logs/                  # CSV metric logs
    ├── *.png                  # Plots and figures
    └── summary.json           # Evaluation summary
```

## How It Works

> **📖 For a detailed system architecture guide, see [ARCHITECTURE.md](ARCHITECTURE.md)**  
> The architecture guide provides comprehensive documentation of system components, data flow, execution flow, algorithms, and the perception-decision-action loop.

### 1. Simulation Environment

- **Intersection**: Single four-way intersection (North-South and East-West)
- **Vehicles**: Rectangular vehicles spawn stochastically and move toward stop lines
- **Traffic Signals**: Two phases (NS green or EW green)
- **Behavior**: 
  - Red light → vehicles stop and accumulate waiting time
  - Green light → vehicles pass through and exit

### 2. Camera-Based Perception

The perception module uses **classical computer vision** (no deep learning):

1. **ROI Definition**: Defines regions of interest near stop lines for each direction
2. **Frame Processing**:
   - Convert to grayscale
   - Apply thresholding
   - Optional morphology (opening/closing)
   - Find contours
   - Count vehicles (based on contour area threshold)
3. **Visualization**: Overlays ROI rectangles, bounding boxes, and counts

### 3. Agentic Controller

The **AgenticAdaptiveController** implements adaptive signal control:

- **Decision Cycle**: Updates vehicle counts every 1 second
- **Phase Selection**: Chooses direction with higher vehicle density
- **Green Time Formula**: 
  ```
  T_green = min(T_max, T_base + alpha × N)
  ```
  where:
  - `T_max` = Maximum green time (30s)
  - `T_base` = Base green time (5s)
  - `alpha` = Multiplier (0.5)
  - `N` = Vehicle count
- **Hysteresis**: Minimum switch interval (3s) prevents flickering

### 4. Fixed-Time Controller

The **FixedTimeController** alternates phases with constant durations (10 seconds each).

### 5. Ambulance Priority System 🚑

The system implements an **intelligent emergency vehicle priority mechanism** that overrides normal traffic signal control to ensure ambulances can pass through the intersection with minimal delay.

#### Key Features

- **Real-time Detection**: System continuously monitors all vehicles for emergency vehicles
- **Immediate Response**: Signal switches instantly to green for ambulance direction
- **Visual Alerts**: Multiple visual indicators notify users of ambulance presence
- **Priority Override**: Normal signal control is suspended until ambulance clears
- **Configurable**: All parameters can be adjusted in configuration file

#### How It Works

1. **Ambulance Spawning**: 
   - Emergency vehicles spawn randomly at a low, configurable rate (~0.08% per frame)
   - Can appear from any direction (North, South, East, West)
   - Spawn timing is unpredictable to simulate real-world scenarios

2. **Visual Identification**: 
   - Ambulances rendered in bright red (`RGB(255, 50, 50)`)
   - Distinctive white horizontal/vertical emergency stripes
   - Easily distinguishable from regular vehicles (blue/green)

3. **Automatic Detection**: 
   - Controller scans all active vehicles every decision cycle
   - Identifies vehicles with `is_ambulance=True` flag
   - Detection works for both agentic and fixed-time controllers

4. **Priority Override Mechanism**: 
   When an ambulance is detected:
   - ✅ Signal **immediately switches** to give green light to ambulance's direction
   - ✅ **Maximum green time** (30s) allocated to ensure ambulance clears intersection
   - ✅ **HUD displays** "AMBULANCE DETECTED!" alert with direction information
   - ✅ **Debug logs** show ambulance emoji (🚑) next to affected direction counts
   - ✅ **Console notifications** with timestamp and direction details

5. **Signal Return to Normal**:
   - Once ambulance passes through, normal signal control resumes
   - System continues monitoring for additional emergency vehicles

#### Configuration

In [src/config.py](src/config.py):
```python
# Ambulance Visual Settings
AMBULANCE_COLOR = (255, 50, 50)              # Bright red body
AMBULANCE_STRIPE_COLOR = (255, 255, 255)     # White emergency stripes
AMBULANCE_STRIPE_WIDTH = 3                   # Stripe thickness in pixels

# Ambulance Spawning
AMBULANCE_SPAWN_RATE = 0.0008                # Probability per frame (~0.08%)
                                             # At 60 FPS: avg 1 ambulance every ~21 seconds

# Priority System Control
AMBULANCE_PRIORITY_ENABLED = True            # Enable/disable entire priority system
```

#### Visual Indicators

- **Vehicle Appearance**: 
  - Bright red rectangular body
  - White horizontal stripes (NS direction) or vertical stripes (EW direction)
  - Larger than regular vehicles for visibility

- **HUD Alert**: 
  - Red text message: "AMBULANCE DETECTED!"
  - Shows affected direction: "Direction: NS" or "Direction: EW"
  - Displayed in top-left corner of simulation window

- **Debug Logs**: 
  - Ambulance emoji (🚑) appears next to vehicle counts
  - Example: `N_NS=2 | N_EW=1🚑` indicates ambulance in EW direction

- **Console Output**: 
  ```
  [AMBULANCE SPAWNED] 🚑 Direction: W, Lane: 0, Time: 7.3s
  [AMBULANCE PRIORITY] t=7.3s | Switching NS->EW for ambulance!
  ```

#### Testing the Feature

1. **Run the simulation**:
   ```bash
   python src/main.py --controller agentic
   ```

2. **Wait for ambulance spawn** (usually within 20-30 seconds)

3. **Observe the behavior**:
   - Watch for bright red vehicle with white stripes
   - Note the HUD alert appearing
   - See the signal immediately switch to green for ambulance direction
   - Check console for spawn and priority override messages

4. **Adjust spawn rate for testing**:
   In `src/config.py`, temporarily increase `AMBULANCE_SPAWN_RATE` to `0.005` for more frequent spawns during testing.

#### Implementation Details

The priority system is implemented in the agentic controller's decision logic:

```python
# Check for ambulances in any direction
ambulance_directions = self._detect_ambulance(vehicles)

if ambulance_directions:
    # Prioritize direction with ambulance
    if "N" in ambulance_directions or "S" in ambulance_directions:
        next_phase = "NS"
    else:
        next_phase = "EW"
    
    # Give maximum green time for ambulance clearance
    green_time = T_MAX_GREEN  # 30 seconds
    
    # Log priority activation
    print(f"[AMBULANCE PRIORITY] t={current_time:.1f}s | Switching to {next_phase} for ambulance!")
```

## Metrics and Evaluation

### Tracked Metrics

- **Waiting Time**: Time each vehicle spends stopped
- **Queue Length**: Number of vehicles waiting at each time step
- **Throughput**: Total number of vehicles that passed through

### Output Files

- **CSV Logs**: `assets_out/logs/{controller}_episode_{id}_{timestamp}.csv`
- **Vehicle Data**: `assets_out/logs/{controller}_episode_{id}_{timestamp}_vehicles.csv`
- **Summary JSON**: `assets_out/summary.json` (from evaluation)

### Generated Figures

- `system_architecture.png`: System block diagram
- `agent_loop.png`: Perception-decision-action cycle diagram
- `waiting_time_comparison.png`: Average waiting time comparison
- `queue_length_comparison.png`: Average queue length comparison
- `time_series_comparison.png`: Time series plots
- `camera_detection.png`: Screenshot with detection overlays

## Configuration

All tunable parameters are in `src/config.py`:

- **Simulation**: Window size, FPS, vehicle properties
- **Traffic Signals**: Green time limits, yellow time
- **Vehicle Spawning**: Spawn rates for NS and EW directions
- **Vision Processing**: ROI sizes, threshold values, morphology settings
- **Agent**: Decision interval, green time formula parameters

## Example Workflow

### 1. Run a Quick Demo

```bash
# Run agentic controller for 30 seconds
python -m src.main --controller agentic --duration 30

# Press 'S' during simulation to save detection screenshot
```

### 2. Compare Controllers

```bash
# Run evaluation (3 episodes each, 60 seconds each)
python -m src.metrics.evaluate --episodes 3 --duration 60

# Generate comparison plots
python -m src.metrics.plots
```

### 3. Analyze Results

- Check `assets_out/summary.json` for numerical comparison
- View plots in `assets_out/` directory
- Examine CSV logs in `assets_out/logs/`

## Recording a Demo Video

To record a 3-minute demo video:

1. **Use screen recording software**:
   - Windows: Built-in Game Bar (Win+G) or OBS Studio
   - macOS: QuickTime Player or ScreenFlow
   - Linux: OBS Studio or SimpleScreenRecorder

2. **Run the simulation**:
   ```bash
   python -m src.main --controller agentic --duration 180
   ```

3. **During recording**:
   - Show the simulation window
   - Press 'S' to demonstrate screenshot capture
   - Let it run to show adaptive behavior
   - Show metrics summary at the end

4. **Tips**:
   - Start with agentic controller to show detection overlays
   - Switch to fixed-time controller for comparison
   - Zoom in on ROI regions to show detection details
   - Show the metrics summary at the end

## Troubleshooting

### OpenCV Not Found

If you see: `ERROR: opencv-python is not installed`

```bash
pip install opencv-python
```

### Pygame Display Issues

If the window doesn't appear:
- Check that you have a display (not running headless)
- Try: `export DISPLAY=:0` (Linux)

### Import Errors

If you see import errors:
- Make sure you're running from the project root directory
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.10+)

## Technical Details

### Vision Processing Pipeline

1. **Frame Capture**: Convert pygame surface to numpy array
2. **ROI Extraction**: Crop regions near stop lines
3. **Preprocessing**: Grayscale conversion
4. **Thresholding**: Binary threshold (value: 127)
5. **Morphology**: Optional opening/closing (kernel: 5x5)
6. **Contour Detection**: Find external contours
7. **Vehicle Counting**: Filter by area (min: 50 pixels)

### Agent Decision Logic

```python
if remaining_time <= 0.5:  # Green time almost up
    if current_phase has vehicles:
        extend current phase with adaptive time
    else:
        switch to phase with more vehicles
        calculate: T_green = min(T_max, T_base + alpha × N)
```

## License

This project is licensed under the **MIT License** - see below for details.

The MIT License is a permissive open-source license that allows anyone to:
- ✅ Use the software for commercial purposes
- ✅ Modify the software
- ✅ Distribute the software
- ✅ Use the software privately
- ✅ Sublicense the software

**Choosing a License:**
- **MIT License** (Recommended): Simple, permissive, widely used in academia and industry
- **Apache 2.0**: Similar to MIT but includes patent grants
- **GPL v3**: Copyleft license requiring derivatives to also be open source

For more information on choosing a license, visit: https://choosealicense.com

### MIT License

```
MIT License

Copyright (c) 2026 [Your Team Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

*Note: Replace "[Your Team Name]" with your actual team or individual name(s)*

## Author

Created as a complete implementation of an agentic AI system for traffic signal control.

## Acknowledgments

This project was developed as part of an MS-level Agentic AI course, demonstrating:
- Autonomous agent design with perception-decision-action loops
- Computer vision-based sensing
- Adaptive decision-making algorithms
- Real-time system simulation
- Emergency vehicle priority handling

---

**Note**: This project uses classical computer vision (no deep learning) as specified. All vehicle detection is performed using thresholding, morphology, and contour detection techniques.

