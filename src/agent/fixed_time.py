"""
Fixed-time traffic signal controller.
Alternates phases with constant durations.
"""

from src.agent.base import Controller
from src.config import FIXED_GREEN_TIME, YELLOW_TIME, DEBUG


class FixedTimeController(Controller):
    """Fixed-time controller that alternates phases at fixed intervals."""
    
    def __init__(self):
        """Initialize fixed-time controller."""
        self.last_switch_time = 0.0
    
    def decide(self, current_time, current_phase, current_state, remaining_time):
        """
        Decide when to switch phases.
        
        Args:
            current_time: Current simulation time
            current_phase: Current phase ('NS' or 'EW')
            current_state: Current signal state
            remaining_time: Remaining time in current phase
        
        Returns:
            tuple: (phase, duration) or (None, None)
        """
        # If green time is up, switch to other phase
        if current_state == 'GREEN' and remaining_time <= 0.1:
            new_phase = 'EW' if current_phase == 'NS' else 'NS'
            if DEBUG:
                print(f"[DEBUG] FIXED-TIME: t={current_time:.1f}s | switching {current_phase} -> {new_phase} | duration={FIXED_GREEN_TIME:.1f}s")
            return (new_phase, FIXED_GREEN_TIME)
        
        return (None, None)  # Keep current phase
    
    def update(self, current_time, can_move_ns, can_move_ew, vehicles=None):
        """Update method for compatibility (not used in fixed-time)."""
        pass

