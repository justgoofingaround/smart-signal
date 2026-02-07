"""
Traffic intersection environment.
Main simulation loop and rendering.
"""

import pygame
import numpy as np
from src.config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, BACKGROUND_COLOR, ROAD_COLOR,
    LANE_MARKING_COLOR, INTERSECTION_CENTER_X, INTERSECTION_CENTER_Y,
    ROAD_WIDTH, STOP_LINE_OFFSET, DEBUG
)
from src.sim.vehicle import Vehicle
from src.sim.signal import TrafficSignal
from src.sim.spawner import VehicleSpawner


class TrafficEnvironment:
    """Main traffic intersection simulation environment."""
    
    def __init__(self, controller):
        """
        Initialize environment.
        
        Args:
            controller: Controller instance (fixed-time or agentic)
        """
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Agentic AI Traffic Signal Control")
        self.clock = pygame.time.Clock()
        
        self.controller = controller
        self.signal = TrafficSignal()
        self.spawner = VehicleSpawner()
        self.vehicles = []
        
        self.running = True
        self.simulation_time = 0.0
        self.last_spawn_check = {'N': 0.0, 'S': 0.0, 'E': 0.0, 'W': 0.0}
        self.throughput = 0  # Cumulative count of vehicles that exited
        
        # Initialize signal with minimum green time
        from src.config import MIN_GREEN_TIME
        self.signal.set_phase('NS', MIN_GREEN_TIME, 0.0)
    
    def update(self, dt):
        """Update simulation state."""
        self.simulation_time += dt
        
        # Spawn vehicles (including occasional ambulances)
        for direction in ['N', 'S', 'E', 'W']:
            should_spawn, lane = self.spawner.should_spawn(direction, self.vehicles)
            if should_spawn:
                # Check if this should be an ambulance (rare event)
                is_ambulance = self.spawner.should_spawn_ambulance()
                vehicle = self.spawner.spawn_vehicle(direction, self.simulation_time, lane, is_ambulance)
                self.vehicles.append(vehicle)
                if is_ambulance and DEBUG:
                    print(f"[AMBULANCE SPAWNED] 🚑 Direction: {direction}, Lane: {lane}, Time: {self.simulation_time:.1f}s")
        
        # Update signal state FIRST (countdown timer)
        self.signal.update(dt)
        
        # Update controller (agentic controllers need this)
        if hasattr(self.controller, 'update'):
            can_move_ns = self.signal.can_move('N') or self.signal.can_move('S')
            can_move_ew = self.signal.can_move('E') or self.signal.can_move('W')
            # Pass vehicles list to controller for ambulance detection
            self.controller.update(self.simulation_time, can_move_ns, can_move_ew, self.vehicles)
        
        # Get controller decision AFTER signal update
        phase, duration = self.controller.decide(
            self.simulation_time,
            self.signal.current_phase,
            self.signal.state,
            self.signal.remaining_time
        )
        
        # Update signal if controller made a decision
        if phase and duration:
            self.signal.set_phase(phase, duration, self.simulation_time)
        
        # Update vehicles
        exited_count = 0
        for vehicle in self.vehicles:
            can_move = self.signal.can_move(vehicle.direction)
            vehicle.update(dt, self.simulation_time, can_move, self.vehicles)
            if vehicle.has_exited:
                exited_count += 1
        
        # Update throughput and remove exited vehicles
        self.throughput += exited_count
        self.vehicles = [v for v in self.vehicles if not v.has_exited]
        
        # Debug prints every second
        if DEBUG and int(self.simulation_time) != int(self.simulation_time - dt):
            queue_length = sum(1 for v in self.vehicles if v.is_waiting)
            print(f"[DEBUG] t={self.simulation_time:.1f}s | phase={self.signal.get_phase()} | state={self.signal.state} | queue={queue_length} | throughput={self.throughput}")
    
    def draw_intersection(self):
        """Draw the intersection and roads with lane markings."""
        # Background
        self.screen.fill(BACKGROUND_COLOR)
        
        # Draw road edges (slightly darker than road)
        edge_color = (30, 30, 30)
        edge_width = 2
        
        # Vertical road (North-South)
        road_rect = pygame.Rect(
            INTERSECTION_CENTER_X - ROAD_WIDTH // 2,
            0,
            ROAD_WIDTH,
            WINDOW_HEIGHT
        )
        pygame.draw.rect(self.screen, ROAD_COLOR, road_rect)
        # Left edge
        pygame.draw.line(
            self.screen, edge_color,
            (INTERSECTION_CENTER_X - ROAD_WIDTH // 2, 0),
            (INTERSECTION_CENTER_X - ROAD_WIDTH // 2, WINDOW_HEIGHT),
            edge_width
        )
        # Right edge
        pygame.draw.line(
            self.screen, edge_color,
            (INTERSECTION_CENTER_X + ROAD_WIDTH // 2, 0),
            (INTERSECTION_CENTER_X + ROAD_WIDTH // 2, WINDOW_HEIGHT),
            edge_width
        )
        
        # Horizontal road (East-West)
        road_rect = pygame.Rect(
            0,
            INTERSECTION_CENTER_Y - ROAD_WIDTH // 2,
            WINDOW_WIDTH,
            ROAD_WIDTH
        )
        pygame.draw.rect(self.screen, ROAD_COLOR, road_rect)
        # Top edge
        pygame.draw.line(
            self.screen, edge_color,
            (0, INTERSECTION_CENTER_Y - ROAD_WIDTH // 2),
            (WINDOW_WIDTH, INTERSECTION_CENTER_Y - ROAD_WIDTH // 2),
            edge_width
        )
        # Bottom edge
        pygame.draw.line(
            self.screen, edge_color,
            (0, INTERSECTION_CENTER_Y + ROAD_WIDTH // 2),
            (WINDOW_WIDTH, INTERSECTION_CENTER_Y + ROAD_WIDTH // 2),
            edge_width
        )
        
        # Draw lane dividers for 4-lane roads
        from src.config import NUM_LANES_PER_DIRECTION, LANE_WIDTH
        dash_length = 10
        dash_gap = 5
        
        # Vertical road (North-South): Draw 3 lane dividers (between 4 lanes)
        # Lane positions: left to right: lane0, divider, lane1, center, lane2, divider, lane3
        for lane_div in range(1, NUM_LANES_PER_DIRECTION * 2):  # 1, 2, 3 dividers
            divider_x = INTERSECTION_CENTER_X - ROAD_WIDTH // 2 + lane_div * LANE_WIDTH
            y = 0
            while y < WINDOW_HEIGHT:
                # Skip intersection area
                if not (INTERSECTION_CENTER_Y - ROAD_WIDTH // 2 < y < INTERSECTION_CENTER_Y + ROAD_WIDTH // 2):
                    # Center divider is solid, others are dashed
                    if lane_div == NUM_LANES_PER_DIRECTION:
                        # Center divider (solid line)
                        pygame.draw.line(
                            self.screen, LANE_MARKING_COLOR,
                            (divider_x, y),
                            (divider_x, min(y + dash_length * 2, WINDOW_HEIGHT)),
                            2
                        )
                        y += dash_length * 2
                    else:
                        # Side dividers (dashed)
                        pygame.draw.line(
                            self.screen, LANE_MARKING_COLOR,
                            (divider_x, y),
                            (divider_x, min(y + dash_length, WINDOW_HEIGHT)),
                            1
                        )
                        y += dash_length + dash_gap
                else:
                    y += dash_length + dash_gap
        
        # Horizontal road (East-West): Draw 3 lane dividers (between 4 lanes)
        for lane_div in range(1, NUM_LANES_PER_DIRECTION * 2):  # 1, 2, 3 dividers
            divider_y = INTERSECTION_CENTER_Y - ROAD_WIDTH // 2 + lane_div * LANE_WIDTH
            x = 0
            while x < WINDOW_WIDTH:
                # Skip intersection area
                if not (INTERSECTION_CENTER_X - ROAD_WIDTH // 2 < x < INTERSECTION_CENTER_X + ROAD_WIDTH // 2):
                    # Center divider is solid, others are dashed
                    if lane_div == NUM_LANES_PER_DIRECTION:
                        # Center divider (solid line)
                        pygame.draw.line(
                            self.screen, LANE_MARKING_COLOR,
                            (x, divider_y),
                            (min(x + dash_length * 2, WINDOW_WIDTH), divider_y),
                            2
                        )
                        x += dash_length * 2
                    else:
                        # Side dividers (dashed)
                        pygame.draw.line(
                            self.screen, LANE_MARKING_COLOR,
                            (x, divider_y),
                            (min(x + dash_length, WINDOW_WIDTH), divider_y),
                            1
                        )
                        x += dash_length + dash_gap
                else:
                    x += dash_length + dash_gap
        
        # Draw stop lines (thicker, solid)
        stop_line_width = 4
        # North stop line
        pygame.draw.line(
            self.screen, LANE_MARKING_COLOR,
            (INTERSECTION_CENTER_X - ROAD_WIDTH // 2, INTERSECTION_CENTER_Y - STOP_LINE_OFFSET),
            (INTERSECTION_CENTER_X + ROAD_WIDTH // 2, INTERSECTION_CENTER_Y - STOP_LINE_OFFSET),
            stop_line_width
        )
        # South stop line
        pygame.draw.line(
            self.screen, LANE_MARKING_COLOR,
            (INTERSECTION_CENTER_X - ROAD_WIDTH // 2, INTERSECTION_CENTER_Y + STOP_LINE_OFFSET),
            (INTERSECTION_CENTER_X + ROAD_WIDTH // 2, INTERSECTION_CENTER_Y + STOP_LINE_OFFSET),
            stop_line_width
        )
        # East stop line
        pygame.draw.line(
            self.screen, LANE_MARKING_COLOR,
            (INTERSECTION_CENTER_X + STOP_LINE_OFFSET, INTERSECTION_CENTER_Y - ROAD_WIDTH // 2),
            (INTERSECTION_CENTER_X + STOP_LINE_OFFSET, INTERSECTION_CENTER_Y + ROAD_WIDTH // 2),
            stop_line_width
        )
        # West stop line
        pygame.draw.line(
            self.screen, LANE_MARKING_COLOR,
            (INTERSECTION_CENTER_X - STOP_LINE_OFFSET, INTERSECTION_CENTER_Y - ROAD_WIDTH // 2),
            (INTERSECTION_CENTER_X - STOP_LINE_OFFSET, INTERSECTION_CENTER_Y + ROAD_WIDTH // 2),
            stop_line_width
        )
    
    def draw(self, detection_overlay=None):
        """
        Draw everything.
        
        Args:
            detection_overlay: Optional overlay surface from perception module
        """
        self.draw_intersection()
        
        # Draw vehicles
        for vehicle in self.vehicles:
            vehicle.draw(self.screen)
        
        # Draw traffic signals
        self.signal.draw(self.screen)
        
        # Draw detection overlay if provided
        if detection_overlay is not None:
            self.screen.blit(detection_overlay, (0, 0))
        
        # Draw HUD (Heads-Up Display)
        self.draw_hud()
    
    def get_frame_array(self):
        """Get current frame as numpy array for OpenCV processing."""
        return pygame.surfarray.array3d(self.screen).swapaxes(0, 1)
    
    def run(self):
        """Main simulation loop."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # Convert to seconds
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_s:
                        # Save screenshot
                        pygame.image.save(self.screen, "assets_out/camera_detection.png")
                        print("Screenshot saved to assets_out/camera_detection.png")
            
            # Update
            self.update(dt)
            
            # Draw
            self.draw()
            
            pygame.display.flip()
        
        pygame.quit()
    
    def draw_hud(self):
        """Draw on-screen HUD with simulation information."""
        font_small = pygame.font.Font(None, 20)
        font_medium = pygame.font.Font(None, 24)
        font_large = pygame.font.Font(None, 28)
        
        # Calculate HUD height dynamically based on what we need to show
        base_height = 140
        ambulance_height = 30 if hasattr(self.controller, 'ambulance_detected') else 0
        hud_height = base_height + ambulance_height
        
        # Background panel for HUD (semi-transparent)
        hud_rect = pygame.Rect(10, 10, 250, hud_height)
        hud_surface = pygame.Surface((hud_rect.width, hud_rect.height))
        hud_surface.set_alpha(200)
        hud_surface.fill((0, 0, 0))
        self.screen.blit(hud_surface, hud_rect.topleft)
        
        y_offset = 15
        
        # Title
        title = font_large.render("Traffic Control HUD", True, (255, 255, 255))
        self.screen.blit(title, (15, y_offset))
        y_offset += 30
        
        # Current phase
        phase_text = f"Phase: {self.signal.get_phase()}"
        phase_color = (0, 255, 0) if self.signal.state == 'GREEN' else (255, 255, 0) if self.signal.state == 'YELLOW' else (255, 0, 0)
        phase_surface = font_medium.render(phase_text, True, phase_color)
        self.screen.blit(phase_surface, (15, y_offset))
        y_offset += 25
        
        # Time remaining
        time_text = f"Time: {max(0, self.signal.remaining_time):.1f}s"
        time_surface = font_small.render(time_text, True, (255, 255, 255))
        self.screen.blit(time_surface, (15, y_offset))
        y_offset += 22
        
        # Vehicle counts (from actual vehicles, not detection)
        ns_count = sum(1 for v in self.vehicles if v.direction in ['N', 'S'] and not v.has_exited)
        ew_count = sum(1 for v in self.vehicles if v.direction in ['E', 'W'] and not v.has_exited)
        count_text = f"NS: {ns_count} | EW: {ew_count}"
        count_surface = font_small.render(count_text, True, (200, 200, 255))
        self.screen.blit(count_surface, (15, y_offset))
        y_offset += 22
        
        # Throughput
        throughput_text = f"Throughput: {self.throughput}"
        throughput_surface = font_small.render(throughput_text, True, (150, 255, 150))
        self.screen.blit(throughput_surface, (15, y_offset))
        
        # If agentic controller, show detected counts
        if hasattr(self.controller, 'current_vehicle_counts'):
            y_offset += 25
            detected_text = f"Detected: NS={self.controller.current_vehicle_counts.get('NS', 0)} EW={self.controller.current_vehicle_counts.get('EW', 0)}"
            detected_surface = font_small.render(detected_text, True, (255, 200, 100))
            self.screen.blit(detected_surface, (15, y_offset))
        
        # Ambulance alert indicator
        if hasattr(self.controller, 'ambulance_detected'):
            if self.controller.ambulance_detected.get('NS', False) or self.controller.ambulance_detected.get('EW', False):
                y_offset += 25
                ambulance_text = "AMBULANCE DETECTED!"
                ambulance_surface = font_medium.render(ambulance_text, True, (255, 50, 50))
                self.screen.blit(ambulance_surface, (15, y_offset))
                
                # Show which direction
                directions = []
                if self.controller.ambulance_detected.get('NS', False):
                    directions.append("NS")
                if self.controller.ambulance_detected.get('EW', False):
                    directions.append("EW")
                if directions:
                    y_offset += 20
                    dir_text = f"Direction: {', '.join(directions)}"
                    dir_surface = font_small.render(dir_text, True, (255, 150, 150))
                    self.screen.blit(dir_surface, (15, y_offset))
    
    def get_vehicles(self):
        """Get current vehicles list."""
        return self.vehicles
    
    def get_signal_state(self):
        """Get current signal state."""
        return {
            'phase': self.signal.get_phase(),
            'state': self.signal.state,
            'remaining_time': self.signal.remaining_time
        }

