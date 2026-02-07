"""
Traffic signal state and rendering.
"""

import pygame
from src.config import (
    INTERSECTION_CENTER_X, INTERSECTION_CENTER_Y,
    RED_LIGHT_COLOR, YELLOW_LIGHT_COLOR, GREEN_LIGHT_COLOR,
    LIGHT_OFF_COLOR, STOP_LINE_OFFSET, ROAD_WIDTH
)


class TrafficSignal:
    """Manages traffic signal state and rendering."""
    
    def __init__(self):
        """Initialize traffic signal with NS green (North-South has right of way)."""
        self.current_phase = 'NS'  # 'NS' or 'EW'
        self.state = 'GREEN'  # 'RED', 'YELLOW', 'GREEN'
        self.phase_start_time = 0.0
        self.remaining_time = 0.0
        self.pending_phase = None  # Phase to switch to after yellow
        self.pending_duration = 0.0
    
    def set_phase(self, phase, duration, current_time):
        """
        Set the current phase and duration.
        
        Args:
            phase: 'NS' or 'EW'
            duration: Duration in seconds
            current_time: Current simulation time
        """
        if phase != self.current_phase:
            # Transition: go to yellow first if currently green
            if self.state == 'GREEN':
                self.state = 'YELLOW'
                self.remaining_time = 2.0  # Yellow time
                # Store the new phase to switch to after yellow
                self.pending_phase = phase
                self.pending_duration = duration
            else:
                # Already in yellow or red, switch immediately
                self.current_phase = phase
                self.state = 'GREEN'
                self.remaining_time = duration
                self.pending_phase = None
        else:
            # Same phase, extend green time
            if self.state == 'GREEN':
                self.remaining_time = duration
            self.pending_phase = None
        
        self.phase_start_time = current_time
    
    def get_phase(self):
        """Get current phase."""
        return self.current_phase
    
    def update(self, dt):
        """
        Update signal state.
        
        Args:
            dt: Time delta in seconds
        """
        self.remaining_time -= dt
        if self.remaining_time <= 0:
            if self.state == 'YELLOW':
                # Yellow finished, switch to pending phase or alternate
                if self.pending_phase is not None:
                    self.current_phase = self.pending_phase
                    self.remaining_time = self.pending_duration
                    self.pending_phase = None
                    self.pending_duration = 0.0
                    self.state = 'GREEN'
                else:
                    # Fallback: alternate phase
                    self.current_phase = 'EW' if self.current_phase == 'NS' else 'NS'
                    self.remaining_time = 5.0  # Default green time
                    self.state = 'GREEN'
            elif self.state == 'GREEN':
                # Green finished, go to yellow (but only if no pending phase change)
                # Don't auto-transition if controller is managing it
                if self.pending_phase is None:
                    self.state = 'YELLOW'
                    self.remaining_time = 2.0
    
    def can_move(self, direction):
        """
        Check if vehicles in a direction can move.
        
        Args:
            direction: 'N', 'S', 'E', or 'W'
        """
        if self.state == 'RED':
            return False
        if self.state == 'YELLOW':
            # Allow movement during yellow if it's their phase
            if self.current_phase == 'NS' and direction in ['N', 'S']:
                return True
            if self.current_phase == 'EW' and direction in ['E', 'W']:
                return True
            return False
        # GREEN
        if self.current_phase == 'NS' and direction in ['N', 'S']:
            return True
        if self.current_phase == 'EW' and direction in ['E', 'W']:
            return True
        return False
    
    def draw(self, surface):
        """Draw realistic 3-light traffic signals at the intersection."""
        light_radius = 6
        light_spacing = 8
        housing_width = 20
        housing_height = 50
        offset = STOP_LINE_OFFSET + 30
        
        # Helper function to draw a traffic light
        def draw_traffic_light(x, y, is_ns_green, is_ew_green, is_yellow, is_horizontal=False):
            if is_horizontal:
                # Draw horizontal traffic light (for South signal)
                # Draw housing (dark rounded rectangle) - swapped width/height
                housing_rect = pygame.Rect(x - housing_height // 2, y - housing_width // 2, 
                                         housing_height, housing_width)
                pygame.draw.rect(surface, (40, 40, 40), housing_rect, border_radius=3)
                pygame.draw.rect(surface, (20, 20, 20), housing_rect, width=2, border_radius=3)
                
                # Draw three lights (red, yellow, green) from left to right
                # Red light (left)
                red_x = x - housing_height // 2 + 8
                if not is_ns_green and not is_ew_green and not is_yellow:
                    # Red is on
                    pygame.draw.circle(surface, RED_LIGHT_COLOR, (red_x, y), light_radius)
                    pygame.draw.circle(surface, (255, 100, 100), (red_x, y), light_radius - 2)
                else:
                    # Red is off
                    pygame.draw.circle(surface, (60, 20, 20), (red_x, y), light_radius)
                    pygame.draw.circle(surface, (40, 10, 10), (red_x, y), light_radius - 2)
                
                # Yellow light (middle) - only on during transition
                yellow_x = x
                if is_yellow:
                    pygame.draw.circle(surface, YELLOW_LIGHT_COLOR, (yellow_x, y), light_radius)
                    pygame.draw.circle(surface, (255, 255, 150), (yellow_x, y), light_radius - 2)
                else:
                    pygame.draw.circle(surface, (60, 60, 20), (yellow_x, y), light_radius)
                    pygame.draw.circle(surface, (40, 40, 10), (yellow_x, y), light_radius - 2)
                
                # Green light (right)
                green_x = x + housing_height // 2 - 8
                if is_ns_green or is_ew_green:
                    # Green is on
                    pygame.draw.circle(surface, GREEN_LIGHT_COLOR, (green_x, y), light_radius)
                    pygame.draw.circle(surface, (150, 255, 150), (green_x, y), light_radius - 2)
                else:
                    # Green is off
                    pygame.draw.circle(surface, (20, 60, 20), (green_x, y), light_radius)
                    pygame.draw.circle(surface, (10, 40, 10), (green_x, y), light_radius - 2)
            else:
                # Draw vertical traffic light (default)
                # Draw housing (dark rounded rectangle)
                housing_rect = pygame.Rect(x - housing_width // 2, y - housing_height // 2, 
                                         housing_width, housing_height)
                pygame.draw.rect(surface, (40, 40, 40), housing_rect, border_radius=3)
                pygame.draw.rect(surface, (20, 20, 20), housing_rect, width=2, border_radius=3)
                
                # Draw three lights (red, yellow, green) from top to bottom
                # Red light (top)
                red_y = y - housing_height // 2 + 8
                if not is_ns_green and not is_ew_green and not is_yellow:
                    # Red is on
                    pygame.draw.circle(surface, RED_LIGHT_COLOR, (x, red_y), light_radius)
                    pygame.draw.circle(surface, (255, 100, 100), (x, red_y), light_radius - 2)
                else:
                    # Red is off
                    pygame.draw.circle(surface, (60, 20, 20), (x, red_y), light_radius)
                    pygame.draw.circle(surface, (40, 10, 10), (x, red_y), light_radius - 2)
                
                # Yellow light (middle) - only on during transition
                yellow_y = y
                if is_yellow:
                    pygame.draw.circle(surface, YELLOW_LIGHT_COLOR, (x, yellow_y), light_radius)
                    pygame.draw.circle(surface, (255, 255, 150), (x, yellow_y), light_radius - 2)
                else:
                    pygame.draw.circle(surface, (60, 60, 20), (x, yellow_y), light_radius)
                    pygame.draw.circle(surface, (40, 40, 10), (x, yellow_y), light_radius - 2)
                
                # Green light (bottom)
                green_y = y + housing_height // 2 - 8
                if is_ns_green or is_ew_green:
                    # Green is on
                    pygame.draw.circle(surface, GREEN_LIGHT_COLOR, (x, green_y), light_radius)
                    pygame.draw.circle(surface, (150, 255, 150), (x, green_y), light_radius - 2)
                else:
                    # Green is off
                    pygame.draw.circle(surface, (20, 60, 20), (x, green_y), light_radius)
                    pygame.draw.circle(surface, (10, 40, 10), (x, green_y), light_radius - 2)
        
        # Determine light states
        is_ns_green = (self.current_phase == 'NS' and self.state == 'GREEN')
        is_ew_green = (self.current_phase == 'EW' and self.state == 'GREEN')
        is_yellow = (self.state == 'YELLOW')
        
        # Position signals at the four corners of the intersection box (inside white box)
        # Each signal faces toward its respective road
        corner_offset = ROAD_WIDTH // 2 - 25  # Position at corners, with spacing to avoid overlap
        
        # North signal: Top-left corner, facing north (toward northbound traffic) - horizontal orientation
        draw_traffic_light(
            INTERSECTION_CENTER_X - corner_offset, 
            INTERSECTION_CENTER_Y - corner_offset,
            is_ns_green, False, is_yellow and self.current_phase == 'NS',
            is_horizontal=True  # Draw horizontally
        )
        
        # South signal: Bottom-right corner, facing south (toward southbound traffic) - horizontal orientation
        draw_traffic_light(
            INTERSECTION_CENTER_X + corner_offset,
            INTERSECTION_CENTER_Y + corner_offset,
            is_ns_green, False, is_yellow and self.current_phase == 'NS',
            is_horizontal=True  # Draw horizontally
        )
        
        # East signal: Top-right corner, facing east (toward eastbound traffic)
        draw_traffic_light(
            INTERSECTION_CENTER_X + corner_offset,
            INTERSECTION_CENTER_Y - corner_offset,
            False, is_ew_green, is_yellow and self.current_phase == 'EW'
        )
        
        # West signal: Bottom-left corner, facing west (toward westbound traffic)
        draw_traffic_light(
            INTERSECTION_CENTER_X - corner_offset,
            INTERSECTION_CENTER_Y + corner_offset,
            False, is_ew_green, is_yellow and self.current_phase == 'EW'
        )

