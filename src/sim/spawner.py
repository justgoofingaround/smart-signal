"""
Vehicle spawner with stochastic arrival rates.
"""

import random
from src.config import SPAWN_RATE_NS, SPAWN_RATE_EW, MAX_VEHICLES_PER_DIRECTION, VEHICLE_MIN_GAP, VEHICLE_HEIGHT, WINDOW_WIDTH, WINDOW_HEIGHT


class VehicleSpawner:
    """Manages vehicle spawning with configurable rates."""
    
    def __init__(self):
        """Initialize spawner."""
        self.vehicle_counter = 0
    
    def should_spawn(self, direction, current_vehicles):
        """
        Determine if a vehicle should spawn.
        
        Args:
            direction: 'N', 'S', 'E', or 'W'
            current_vehicles: List of current vehicles
        
        Returns:
            tuple: (should_spawn: bool, lane: int) - Lane assignment if spawning
        """
        from src.config import NUM_LANES_PER_DIRECTION
        
        # Count vehicles per lane in this direction
        lane_counts = [0] * NUM_LANES_PER_DIRECTION
        for vehicle in current_vehicles:
            if vehicle.direction == direction and not vehicle.has_exited:
                if 0 <= vehicle.lane < NUM_LANES_PER_DIRECTION:
                    lane_counts[vehicle.lane] += 1
        
        # Check if any lane has space (max vehicles per lane)
        max_per_lane = MAX_VEHICLES_PER_DIRECTION // NUM_LANES_PER_DIRECTION
        available_lanes = [i for i, count in enumerate(lane_counts) if count < max_per_lane]
        
        if not available_lanes:
            return (False, 0)
        
        # Check if there's a vehicle too close to spawn point in any lane
        spawn_distance = VEHICLE_MIN_GAP + VEHICLE_HEIGHT
        blocked_lanes = set()
        
        for vehicle in current_vehicles:
            if vehicle.direction == direction and not vehicle.has_exited:
                too_close = False
                if direction == 'N':
                    if vehicle.y < spawn_distance:
                        too_close = True
                elif direction == 'S':
                    if vehicle.y > WINDOW_HEIGHT - spawn_distance:
                        too_close = True
                elif direction == 'E':
                    if vehicle.x > WINDOW_WIDTH - spawn_distance:
                        too_close = True
                elif direction == 'W':
                    if vehicle.x < spawn_distance:
                        too_close = True
                
                if too_close:
                    blocked_lanes.add(vehicle.lane)
        
        # Find available lanes that aren't blocked
        free_lanes = [lane for lane in available_lanes if lane not in blocked_lanes]
        
        if not free_lanes:
            return (False, 0)
        
        # Stochastic spawning
        should_spawn = False
        if direction in ['N', 'S']:
            should_spawn = random.random() < SPAWN_RATE_NS
        else:  # E, W
            should_spawn = random.random() < SPAWN_RATE_EW
        
        if should_spawn:
            # Choose lane with fewest vehicles (load balancing)
            lane = min(free_lanes, key=lambda l: lane_counts[l])
            return (True, lane)
        
        return (False, 0)
    
    def should_spawn_ambulance(self):
        """
        Determine if an ambulance should spawn (rare event).
        
        Returns:
            bool: True if ambulance should spawn
        """
        from src.config import AMBULANCE_SPAWN_RATE
        return random.random() < AMBULANCE_SPAWN_RATE
    
    def spawn_vehicle(self, direction, spawn_time, lane, is_ambulance=False):
        """
        Create a new vehicle.
        
        Args:
            direction: 'N', 'S', 'E', or 'W'
            spawn_time: Current simulation time
            lane: Lane number (0 or 1)
            is_ambulance: Whether to spawn as ambulance (priority vehicle)
        
        Returns:
            Vehicle: New vehicle instance
        """
        from src.sim.vehicle import Vehicle
        self.vehicle_counter += 1
        return Vehicle(direction, spawn_time, self.vehicle_counter, lane, is_ambulance)

