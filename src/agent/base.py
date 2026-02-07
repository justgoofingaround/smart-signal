"""
Base controller interface.
"""

from abc import ABC, abstractmethod


class Controller(ABC):
    """Base class for traffic signal controllers."""
    
    @abstractmethod
    def decide(self, current_time, current_phase, current_state, remaining_time):
        """
        Make a decision about traffic signal phase and duration.
        
        Args:
            current_time: Current simulation time
            current_phase: Current phase ('NS' or 'EW')
            current_state: Current signal state ('RED', 'YELLOW', 'GREEN')
            remaining_time: Remaining time in current phase
        
        Returns:
            tuple: (phase, duration) or (None, None) to keep current
        """
        pass

