"""
Agentic adaptive traffic signal controller.
Uses camera-based vehicle detection to adaptively adjust green times.
"""

from src.agent.base import Controller
from src.config import (
    MIN_GREEN_TIME, MAX_GREEN_TIME, BASE_GREEN_TIME, ALPHA,
    MIN_SWITCH_INTERVAL, AGENT_DECISION_INTERVAL, DEBUG
)
from src.perception.vision import VisionDetector


class AgenticAdaptiveController(Controller):
    """Agentic controller that adapts based on vehicle counts."""
    
    def __init__(self):
        """Initialize agentic controller."""
        self.vision_detector = VisionDetector()
        self.last_decision_time = 0.0
        self.last_switch_time = 0.0
        self.phase_start_time = 0.0  # Track when current phase started
        self.current_vehicle_counts = {'NS': 0, 'EW': 0}
        self.ambulance_detected = {'NS': False, 'EW': False}  # Track ambulance presence
        self.frame_array = None
        self.vehicles_list = []  # Store vehicle list for ambulance detection
    
    def update(self, current_time, can_move_ns, can_move_ew, vehicles=None):
        """
        Update controller state (called each frame).
        
        Args:
            current_time: Current simulation time
            can_move_ns: Whether NS vehicles can move
            can_move_ew: Whether EW vehicles can move
            vehicles: List of vehicles in the simulation (for ambulance detection)
        """
        # Store vehicles list for ambulance detection
        if vehicles is not None:
            self.vehicles_list = vehicles
            self._detect_ambulances()
        
        # Update vehicle counts every frame for real-time detection
        # But only log debug info periodically
        if self.frame_array is not None:
            detection_result = self.vision_detector.detect_vehicles(self.frame_array)
            self.current_vehicle_counts['NS'] = detection_result['NS']
            self.current_vehicle_counts['EW'] = detection_result['EW']
        
        # Log debug info periodically
        if current_time - self.last_decision_time >= AGENT_DECISION_INTERVAL:
            self.last_decision_time = current_time
            if DEBUG:
                amb_ns = "🚑" if self.ambulance_detected['NS'] else ""
                amb_ew = "🚑" if self.ambulance_detected['EW'] else ""
                print(f"[DEBUG] t={current_time:.1f}s | N_NS={self.current_vehicle_counts['NS']}{amb_ns} | N_EW={self.current_vehicle_counts['EW']}{amb_ew}")
    
    def set_frame(self, frame_array):
        """
        Set current frame for detection.
        
        Args:
            frame_array: numpy array of current frame
        """
        self.frame_array = frame_array
    
    def get_detection_overlay(self):
        """Get detection overlay for rendering (updates every call)."""
        if self.frame_array is not None:
            # Always run detection to get fresh overlay with updated counts
            result = self.vision_detector.detect_vehicles(self.frame_array)
            # Update counts immediately
            self.current_vehicle_counts['NS'] = result['NS']
            self.current_vehicle_counts['EW'] = result['EW']
            return result.get('overlay', None)
        return None
    
    def decide(self, current_time, current_phase, current_state, remaining_time):
        """
        Make adaptive decision based on vehicle counts.
        
        Args:
            current_time: Current simulation time
            current_phase: Current phase ('NS' or 'EW')
            current_state: Current signal state
            remaining_time: Remaining time in current phase
        
        Returns:
            tuple: (phase, duration) or (None, None)
        """
        # Only make decisions during green phase
        if current_state != 'GREEN':
            return (None, None)
        
        # Initialize phase start time on first decision
        if self.phase_start_time == 0.0:
            self.phase_start_time = current_time
        
        # AMBULANCE PRIORITY: Override normal timing if ambulance detected
        should_switch, ambulance_phase = self._should_prioritize_ambulance(current_phase, current_time)
        if should_switch:
            # Give maximum green time to ambulance direction
            green_time = MAX_GREEN_TIME
            self.last_switch_time = current_time
            self.phase_start_time = current_time
            return (ambulance_phase, green_time)
        
        # Check if minimum green time has elapsed (ensure at least 10s green)
        phase_duration = current_time - self.phase_start_time
        if phase_duration < MIN_GREEN_TIME:
            # Must keep green for at least MIN_GREEN_TIME (10s) before switching
            return (None, None)
        
        # Check minimum switch interval (hysteresis) - additional check
        # This ensures the other direction stays red for at least MIN_SWITCH_INTERVAL
        if self.last_switch_time > 0.0 and current_time - self.last_switch_time < MIN_SWITCH_INTERVAL:
            return (None, None)
        
        # If green time is almost up, decide next phase
        if remaining_time <= 1.0:  # Increased threshold to ensure timely switching
            # Choose phase with more vehicles
            ns_count = self.current_vehicle_counts['NS']
            ew_count = self.current_vehicle_counts['EW']
            
            # Corrected logic: Based on current phase traffic count (the one getting green)
            # If current phase HAS cars waiting: give longer green time (up to MAX)
            # If current phase has NO cars: give shorter green time (MIN)
            
            # Determine which phase to switch to
            if ns_count > ew_count:
                new_phase = 'NS'
                current_count = ns_count
                opposite_count = ew_count
            elif ew_count > ns_count:
                new_phase = 'EW'
                current_count = ew_count
                opposite_count = ns_count
            else:
                # Equal counts, alternate to ensure both directions get green time
                new_phase = 'EW' if current_phase == 'NS' else 'NS'
                current_count = self.current_vehicle_counts[new_phase]
                opposite_count = self.current_vehicle_counts['EW' if new_phase == 'NS' else 'NS']
            
            # Calculate green time based on current phase traffic (the one getting green)
            if current_count > 0:
                # Current phase HAS cars waiting: give longer green time
                # More cars = longer green time, up to MAX
                green_time = min(MAX_GREEN_TIME, BASE_GREEN_TIME + ALPHA * current_count)
                green_time = max(MIN_GREEN_TIME, green_time)  # Ensure at least minimum
                if DEBUG:
                    print(f"[DEBUG] HAS CARS: t={current_time:.1f}s | phase={new_phase} | N_current={current_count} | N_opposite={opposite_count} | green_time={green_time:.1f}s (LONGER)")
            else:
                # Current phase has NO cars: give shorter green time (minimum)
                green_time = MIN_GREEN_TIME
                if DEBUG:
                    print(f"[DEBUG] NO CARS: t={current_time:.1f}s | phase={new_phase} | N_current={current_count} | N_opposite={opposite_count} | green_time={green_time:.1f}s (SHORTER)")
            
            # Handle extension case (if current phase should continue)
            if current_phase == new_phase:
                # Same phase, check if we should extend
                if current_phase == 'NS' and ns_count > ew_count + 2:
                    # Use same logic: if NS has cars, give longer time
                    if ns_count > 0:
                        green_time = min(MAX_GREEN_TIME, BASE_GREEN_TIME + ALPHA * ns_count)
                        green_time = max(MIN_GREEN_TIME, green_time)
                    else:
                        green_time = MIN_GREEN_TIME
                    if DEBUG:
                        print(f"[DEBUG] EXTEND: t={current_time:.1f}s | phase=NS | N_NS={ns_count} | N_EW={ew_count} | green_time={green_time:.1f}s")
                    return (current_phase, green_time)
                elif current_phase == 'EW' and ew_count > ns_count + 2:
                    # Use same logic: if EW has cars, give longer time
                    if ew_count > 0:
                        green_time = min(MAX_GREEN_TIME, BASE_GREEN_TIME + ALPHA * ew_count)
                        green_time = max(MIN_GREEN_TIME, green_time)
                    else:
                        green_time = MIN_GREEN_TIME
                    if DEBUG:
                        print(f"[DEBUG] EXTEND: t={current_time:.1f}s | phase=EW | N_NS={ns_count} | N_EW={ew_count} | green_time={green_time:.1f}s")
                    return (current_phase, green_time)
            
            if DEBUG:
                print(f"[DEBUG] SWITCH: t={current_time:.1f}s | {current_phase}->{new_phase} | N_NS={ns_count} | N_EW={ew_count} | green_time={green_time:.1f}s")
            
            self.last_switch_time = current_time
            self.phase_start_time = current_time  # Reset phase start time
            return (new_phase, green_time)
        
        return (None, None)  # Keep current phase
    
    def _detect_ambulances(self):
        """
        Detect if ambulances are present in NS or EW directions.
        Updates ambulance_detected dictionary.
        """
        from src.config import AMBULANCE_PRIORITY_ENABLED
        
        if not AMBULANCE_PRIORITY_ENABLED:
            return
        
        # Reset ambulance detection
        self.ambulance_detected['NS'] = False
        self.ambulance_detected['EW'] = False
        
        # Check for ambulances in each direction
        for vehicle in self.vehicles_list:
            if vehicle.is_ambulance and not vehicle.has_exited:
                if vehicle.direction in ['N', 'S']:
                    self.ambulance_detected['NS'] = True
                elif vehicle.direction in ['E', 'W']:
                    self.ambulance_detected['EW'] = True
    
    def _should_prioritize_ambulance(self, current_phase, current_time):
        """
        Check if we should switch phase immediately due to ambulance.
        
        Args:
            current_phase: Current traffic phase
            current_time: Current simulation time
        
        Returns:
            tuple: (should_switch, new_phase) or (False, None)
        """
        from src.config import AMBULANCE_PRIORITY_ENABLED
        
        if not AMBULANCE_PRIORITY_ENABLED:
            return (False, None)
        
        # If ambulance detected in opposite direction, switch immediately
        if current_phase == 'NS' and self.ambulance_detected['EW']:
            if DEBUG:
                print(f"[AMBULANCE PRIORITY] t={current_time:.1f}s | Switching NS->EW for ambulance!")
            return (True, 'EW')
        elif current_phase == 'EW' and self.ambulance_detected['NS']:
            if DEBUG:
                print(f"[AMBULANCE PRIORITY] t={current_time:.1f}s | Switching EW->NS for ambulance!")
            return (True, 'NS')
        
        return (False, None)

