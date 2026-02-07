"""
Configuration file for traffic signal control simulation.
All tunable constants are defined here.
"""

# Simulation window
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 600
FPS = 60

# Intersection layout
INTERSECTION_CENTER_X = WINDOW_WIDTH // 2
INTERSECTION_CENTER_Y = WINDOW_HEIGHT // 2
NUM_LANES_PER_DIRECTION = 2  # 2 lanes forward, 2 lanes backward = 4 lanes total per road
LANE_WIDTH = 30  # Width of each lane
ROAD_WIDTH = NUM_LANES_PER_DIRECTION * 2 * LANE_WIDTH  # Total road width (4 lanes = 120 pixels)
STOP_LINE_OFFSET = 50  # Distance from intersection center to stop line

# Vehicle properties
VEHICLE_WIDTH = 20
VEHICLE_HEIGHT = 30
VEHICLE_SPEED = 2.0  # pixels per frame
VEHICLE_MIN_GAP = 30  # Minimum gap between vehicles (reduced to allow more cars)
VEHICLE_COLOR = (100, 150, 255)  # Light blue (default, will use direction-based colors)

# Vehicle colors per direction
VEHICLE_COLORS = {
    'N': (100, 150, 255),  # Light blue
    'S': (255, 150, 100),  # Light orange
    'E': (150, 255, 100),  # Light green
    'W': (255, 100, 150),  # Light pink
}

# Ambulance settings
AMBULANCE_COLOR = (255, 0, 0)  # Pure bright red for ambulance
AMBULANCE_STRIPE_COLOR = (255, 255, 255)  # Pure white stripes
AMBULANCE_SPAWN_RATE = 0.15  # Probability per frame (very high frequency - ~every 1-2 seconds)
AMBULANCE_PRIORITY_ENABLED = True  # Enable ambulance priority system

# Traffic signal timing
FIXED_GREEN_TIME = 10.0  # seconds for fixed-time controller
MIN_GREEN_TIME = 10.0  # Minimum green time (seconds)
MAX_GREEN_TIME = 30.0  # Maximum green time (seconds)
BASE_GREEN_TIME = 10.0  # Base green time (T_base in formula)
ALPHA = 1.0  # Multiplier for vehicle count (alpha in formula)
YELLOW_TIME = 2.0  # Yellow/transition time (seconds)
MIN_SWITCH_INTERVAL = 10.0  # Minimum time before switching again (hysteresis)

# Vehicle spawning
SPAWN_RATE_NS = 0.005  # Probability per frame for North-South direction (reduced to prevent overcrowding)
SPAWN_RATE_EW = 0.005  # Probability per frame for East-West direction (reduced to prevent overcrowding)
MAX_VEHICLES_PER_DIRECTION = 10  # Limit to prevent overflow

# Camera/Perception settings
CAMERA_ROI_NS_WIDTH = 220  # ROI width for North-South detection (increased red area)
CAMERA_ROI_NS_HEIGHT = 180  # ROI height (increased red area to cover more queue)
CAMERA_ROI_EW_WIDTH = 220  # ROI width for East-West detection (increased red area)
CAMERA_ROI_EW_HEIGHT = 180  # ROI height (increased red area to cover more queue)
ROI_OFFSET_FROM_STOP = 5  # ROI offset from stop line (reduced to capture vehicles closer to intersection)

# Vision processing
THRESHOLD_VALUE = 127  # Grayscale threshold
USE_MORPHOLOGY = True
MORPH_KERNEL_SIZE = 5
MIN_CONTOUR_AREA = 50  # Minimum area to count as vehicle (adjusted for adaptive threshold)
CONTOUR_COLOR = (0, 255, 0)  # Green for bounding boxes
ROI_COLOR = (255, 0, 0)  # Red for ROI rectangle

# Agent decision cycle
AGENT_DECISION_INTERVAL = 1.0  # seconds between agent decisions

# Metrics
METRICS_LOG_INTERVAL = 0.1  # seconds between metric updates
LOG_DIR = "assets_out/logs"

# Debug
DEBUG = True  # Enable debug prints

# Colors
BACKGROUND_COLOR = (50, 50, 50)  # Dark gray
ROAD_COLOR = (40, 40, 40)  # Darker gray
LANE_MARKING_COLOR = (200, 200, 200)  # Light gray
RED_LIGHT_COLOR = (255, 0, 0)
YELLOW_LIGHT_COLOR = (255, 255, 0)
GREEN_LIGHT_COLOR = (0, 255, 0)
LIGHT_OFF_COLOR = (60, 60, 60)

