"""
Vehicle class for traffic simulation.
Tracks vehicle position, movement, and waiting time.
"""

import pygame
from src.config import (
    VEHICLE_WIDTH, VEHICLE_HEIGHT, VEHICLE_SPEED,
    VEHICLE_COLOR, VEHICLE_COLORS, INTERSECTION_CENTER_X, INTERSECTION_CENTER_Y,
    STOP_LINE_OFFSET, ROAD_WIDTH, WINDOW_WIDTH, WINDOW_HEIGHT,
    VEHICLE_MIN_GAP
)


class Vehicle:
    """Represents a single vehicle in the simulation."""
    
    def __init__(self, direction, spawn_time, vehicle_id, lane=0, is_ambulance=False):
        """
        Initialize a vehicle.
        
        Args:
            direction: 'N', 'S', 'E', or 'W'
            spawn_time: Simulation time when vehicle was created
            vehicle_id: Unique identifier
            lane: Lane number (0 or 1) for this direction
            is_ambulance: Whether this vehicle is an ambulance (priority)
        """
        self.direction = direction
        self.spawn_time = spawn_time
        self.vehicle_id = vehicle_id
        self.lane = lane  # Lane assignment (0 or 1)
        self.is_ambulance = is_ambulance  # Emergency vehicle flag
        self.waiting_time = 0.0
        self.time_enter_queue = None
        self.time_exit_intersection = None
        self.is_waiting = False
        self.has_exited = False
        
        # Calculate lane offset from road center
        # Lane dividers are drawn at: INTERSECTION_CENTER_X - ROAD_WIDTH // 2 + lane_div * LANE_WIDTH
        # Where lane_div = 1, 2, 3 (dividers between 4 lanes)
        # Lanes are centered between dividers
        from src.config import LANE_WIDTH, NUM_LANES_PER_DIRECTION, ROAD_WIDTH
        
        if direction in ['N', 'S']:
            # Vertical road: lanes are left/right of center
            # Road spans from INTERSECTION_CENTER_X - ROAD_WIDTH // 2 to INTERSECTION_CENTER_X + ROAD_WIDTH // 2
            # Left 2 lanes (S direction): lanes 0 and 1
            # Right 2 lanes (N direction): lanes 0 and 1
            if direction == 'N':
                # N direction: going south (down), use RIGHT side lanes
                # Right lanes start after center divider (lane_div = 2)
                # Lane 0: center between divider 2 and divider 3
                # Lane 1: center between divider 3 and right edge
                lane_center = INTERSECTION_CENTER_X - ROAD_WIDTH // 2 + (NUM_LANES_PER_DIRECTION + lane) * LANE_WIDTH + LANE_WIDTH // 2
            else:  # S
                # S direction: going north (up), use LEFT side lanes
                # Left lanes: before center divider
                # Lane 0: center between left edge and divider 1
                # Lane 1: center between divider 1 and divider 2
                lane_center = INTERSECTION_CENTER_X - ROAD_WIDTH // 2 + lane * LANE_WIDTH + LANE_WIDTH // 2
            self.x = lane_center
            self.lane_x = lane_center  # Target X position to stay in lane
            if direction == 'N':  # Coming from North, going South
                self.y = 0
                self.target_y = WINDOW_HEIGHT
            else:  # S - Coming from South, going North
                self.y = WINDOW_HEIGHT
                self.target_y = 0
        else:  # E or W
            # Horizontal road: lanes are above/below center
            # Road spans from INTERSECTION_CENTER_Y - ROAD_WIDTH // 2 to INTERSECTION_CENTER_Y + ROAD_WIDTH // 2
            # Top 2 lanes (E direction): lanes 0 and 1
            # Bottom 2 lanes (W direction): lanes 0 and 1
            if direction == 'E':
                # E direction: going west (left), use TOP lanes
                # Top lanes: before center divider
                # Lane 0: center between top edge and divider 1
                # Lane 1: center between divider 1 and divider 2
                lane_center = INTERSECTION_CENTER_Y - ROAD_WIDTH // 2 + lane * LANE_WIDTH + LANE_WIDTH // 2
            else:  # W
                # W direction: going east (right), use BOTTOM lanes
                # Bottom lanes start after center divider (lane_div = 2)
                # Lane 0: center between divider 2 and divider 3
                # Lane 1: center between divider 3 and bottom edge
                lane_center = INTERSECTION_CENTER_Y - ROAD_WIDTH // 2 + (NUM_LANES_PER_DIRECTION + lane) * LANE_WIDTH + LANE_WIDTH // 2
            self.y = lane_center
            self.lane_y = lane_center  # Target Y position to stay in lane
            if direction == 'E':  # Coming from East, going West
                self.x = WINDOW_WIDTH
                self.target_x = 0
            else:  # W - Coming from West, going East
                self.x = 0
                self.target_x = WINDOW_WIDTH
        
        # Calculate stop line position
        if direction in ['N', 'S']:
            self.stop_line_y = INTERSECTION_CENTER_Y - STOP_LINE_OFFSET if direction == 'N' else INTERSECTION_CENTER_Y + STOP_LINE_OFFSET
        else:
            self.stop_line_x = INTERSECTION_CENTER_X - STOP_LINE_OFFSET if direction == 'W' else INTERSECTION_CENTER_X + STOP_LINE_OFFSET
    
    def update(self, dt, current_time, can_move, other_vehicles):
        """
        Update vehicle position and state.
        
        Args:
            dt: Time delta in seconds
            current_time: Current simulation time
            can_move: Whether the traffic light allows movement
            other_vehicles: List of other vehicles to check collisions
        """
        if self.has_exited:
            return
        
        # Check if vehicle should stop at intersection
        should_stop = False
        
        if self.direction in ['N', 'S']:
            # Check distance to stop line
            if self.direction == 'N':
                distance_to_stop = abs(self.y - self.stop_line_y)
                if distance_to_stop < VEHICLE_HEIGHT + 5 and not can_move:
                    should_stop = True
            else:  # S
                distance_to_stop = abs(self.y - self.stop_line_y)
                if distance_to_stop < VEHICLE_HEIGHT + 5 and not can_move:
                    should_stop = True
            
            # Check for vehicle ahead in SAME LANE (improved collision detection)
            for other in other_vehicles:
                if other == self or other.has_exited:
                    continue
                # Only check vehicles in the same direction AND same lane
                if other.direction == self.direction and other.lane == self.lane:
                    if self.direction == 'N' and other.y > self.y:
                        # Vehicle ahead going north (downward on screen)
                        gap = other.y - (self.y + VEHICLE_HEIGHT // 2)
                        if gap < VEHICLE_MIN_GAP:
                            should_stop = True
                            break
                    elif self.direction == 'S' and other.y < self.y:
                        # Vehicle ahead going south (upward on screen)
                        gap = (self.y - VEHICLE_HEIGHT // 2) - (other.y + VEHICLE_HEIGHT // 2)
                        if gap < VEHICLE_MIN_GAP:
                            should_stop = True
                            break
        else:  # E or W
            if self.direction == 'E':
                distance_to_stop = abs(self.x - self.stop_line_x)
                if distance_to_stop < VEHICLE_WIDTH + 5 and not can_move:
                    should_stop = True
            else:  # W
                distance_to_stop = abs(self.x - self.stop_line_x)
                if distance_to_stop < VEHICLE_WIDTH + 5 and not can_move:
                    should_stop = True
            
            # Check for vehicle ahead in SAME LANE (improved collision detection)
            for other in other_vehicles:
                if other == self or other.has_exited:
                    continue
                # Only check vehicles in the same direction AND same lane
                if other.direction == self.direction and other.lane == self.lane:
                    if self.direction == 'E' and other.x < self.x:
                        # Vehicle ahead going east (leftward on screen)
                        gap = (self.x - VEHICLE_WIDTH // 2) - (other.x + VEHICLE_WIDTH // 2)
                        if gap < VEHICLE_MIN_GAP:
                            should_stop = True
                            break
                    elif self.direction == 'W' and other.x > self.x:
                        # Vehicle ahead going west (rightward on screen)
                        gap = (other.x - VEHICLE_WIDTH // 2) - (self.x + VEHICLE_WIDTH // 2)
                        if gap < VEHICLE_MIN_GAP:
                            should_stop = True
                            break
        
        # Update waiting state
        if should_stop:
            if not self.is_waiting:
                self.is_waiting = True
                if self.time_enter_queue is None:
                    self.time_enter_queue = current_time
            self.waiting_time += dt
        else:
            self.is_waiting = False
        
        # Move vehicle if not stopped (stay in lane)
        if not should_stop:
            if self.direction == 'N':
                self.y += VEHICLE_SPEED
                # Keep vehicle centered in its lane
                self.x = self.lane_x  # Force alignment to lane center
                if self.y >= WINDOW_HEIGHT:
                    self.has_exited = True
                    if self.time_exit_intersection is None:
                        self.time_exit_intersection = current_time
            elif self.direction == 'S':
                self.y -= VEHICLE_SPEED
                # Keep vehicle centered in its lane
                self.x = self.lane_x  # Force alignment to lane center
                if self.y <= 0:
                    self.has_exited = True
                    if self.time_exit_intersection is None:
                        self.time_exit_intersection = current_time
            elif self.direction == 'E':
                self.x -= VEHICLE_SPEED
                # Keep vehicle centered in its lane
                self.y = self.lane_y  # Force alignment to lane center
                if self.x <= 0:
                    self.has_exited = True
                    if self.time_exit_intersection is None:
                        self.time_exit_intersection = current_time
            else:  # W
                self.x += VEHICLE_SPEED
                # Keep vehicle centered in its lane
                self.y = self.lane_y  # Force alignment to lane center
                if self.x >= WINDOW_WIDTH:
                    self.has_exited = True
                    if self.time_exit_intersection is None:
                        self.time_exit_intersection = current_time
    
    def draw(self, surface):
        """Draw the vehicle as a car sprite with body, wheels, and windshield."""
        if self.has_exited:
            return
        
        # Get color based on ambulance status or direction
        from src.config import AMBULANCE_COLOR, AMBULANCE_STRIPE_COLOR
        if self.is_ambulance:
            car_color = AMBULANCE_COLOR
        else:
            car_color = VEHICLE_COLORS.get(self.direction, VEHICLE_COLOR)
        
        # Calculate position
        x = int(self.x)
        y = int(self.y)
        width = VEHICLE_WIDTH
        height = VEHICLE_HEIGHT
        
        # Determine orientation based on direction
        is_horizontal = self.direction in ['E', 'W']
        
        if is_horizontal:
            # Rotate dimensions for horizontal vehicles
            body_width = height
            body_height = width
            body_x = x - body_width // 2
            body_y = y - body_height // 2
        else:
            # Vertical vehicles
            body_width = width
            body_height = height
            body_x = x - body_width // 2
            body_y = y - body_height // 2
        
        # Draw car body with special ambulance pattern
        body_rect = pygame.Rect(body_x, body_y, body_width, body_height)
        
        if self.is_ambulance:
            # Draw ambulance with bold red and white alternating stripes
            stripe_count = 3
            if is_horizontal:
                stripe_width = body_width // stripe_count
                for i in range(stripe_count):
                    stripe_x = body_x + i * stripe_width
                    stripe_color = AMBULANCE_COLOR if i % 2 == 0 else AMBULANCE_STRIPE_COLOR
                    stripe_rect = pygame.Rect(stripe_x, body_y, stripe_width, body_height)
                    pygame.draw.rect(surface, stripe_color, stripe_rect, border_radius=3 if i == 0 or i == stripe_count-1 else 0)
            else:
                stripe_height = body_height // stripe_count
                for i in range(stripe_count):
                    stripe_y = body_y + i * stripe_height
                    stripe_color = AMBULANCE_COLOR if i % 2 == 0 else AMBULANCE_STRIPE_COLOR
                    stripe_rect = pygame.Rect(body_x, stripe_y, body_width, stripe_height)
                    pygame.draw.rect(surface, stripe_color, stripe_rect, border_radius=3 if i == 0 or i == stripe_count-1 else 0)
            # Draw a bold red border for extra visibility
            pygame.draw.rect(surface, AMBULANCE_COLOR, body_rect, width=3, border_radius=3)
            # Add a yellow outline for even more visibility
            outer_rect = pygame.Rect(body_x - 2, body_y - 2, body_width + 4, body_height + 4)
            pygame.draw.rect(surface, (255, 255, 0), outer_rect, width=1, border_radius=4)
        else:
            # Regular vehicle
            pygame.draw.rect(surface, car_color, body_rect, border_radius=3)
            pygame.draw.rect(surface, (255, 255, 255), body_rect, width=1, border_radius=3)
        
        # Draw wheels (small circles)
        wheel_radius = 3
        if is_horizontal:
            # Front and back wheels (left/right)
            wheel_offset = body_width // 3
            # Front wheel
            pygame.draw.circle(surface, (30, 30, 30), (body_x + wheel_offset, body_y + body_height // 2), wheel_radius)
            pygame.draw.circle(surface, (60, 60, 60), (body_x + wheel_offset, body_y + body_height // 2), wheel_radius - 1)
            # Back wheel
            pygame.draw.circle(surface, (30, 30, 30), (body_x + body_width - wheel_offset, body_y + body_height // 2), wheel_radius)
            pygame.draw.circle(surface, (60, 60, 60), (body_x + body_width - wheel_offset, body_y + body_height // 2), wheel_radius - 1)
        else:
            # Front and back wheels (top/bottom)
            wheel_offset = body_height // 3
            # Front wheel
            pygame.draw.circle(surface, (30, 30, 30), (body_x + body_width // 2, body_y + wheel_offset), wheel_radius)
            pygame.draw.circle(surface, (60, 60, 60), (body_x + body_width // 2, body_y + wheel_offset), wheel_radius - 1)
            # Back wheel
            pygame.draw.circle(surface, (30, 30, 30), (body_x + body_width // 2, body_y + body_height - wheel_offset), wheel_radius)
            pygame.draw.circle(surface, (60, 60, 60), (body_x + body_width // 2, body_y + body_height - wheel_offset), wheel_radius - 1)
        
        # Draw windshield for regular vehicles only (ambulances already have pattern)
        if not self.is_ambulance:
            windshield_color = (200, 220, 255)
            if is_horizontal:
                windshield_rect = pygame.Rect(body_x + body_width // 4, body_y + 2, body_width // 2, 3)
            else:
                windshield_rect = pygame.Rect(body_x + 2, body_y + body_height // 4, 3, body_height // 2)
            pygame.draw.rect(surface, windshield_color, windshield_rect)
    
    def get_rect(self):
        """Get the bounding rectangle of the vehicle."""
        return pygame.Rect(
            self.x - VEHICLE_WIDTH // 2,
            self.y - VEHICLE_HEIGHT // 2,
            VEHICLE_WIDTH,
            VEHICLE_HEIGHT
        )

