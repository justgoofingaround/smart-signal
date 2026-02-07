"""
Metrics logging system.
Tracks waiting time, queue length, and throughput.
"""

import csv
import os
from datetime import datetime
from src.config import LOG_DIR, METRICS_LOG_INTERVAL


class MetricsLogger:
    """Logs simulation metrics to CSV files."""
    
    def __init__(self, controller_name, episode_id=0):
        """
        Initialize metrics logger.
        
        Args:
            controller_name: Name of controller ('fixed' or 'agentic')
            episode_id: Episode identifier
        """
        self.controller_name = controller_name
        self.episode_id = episode_id
        
        # Create log directory
        os.makedirs(LOG_DIR, exist_ok=True)
        
        # CSV file path
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.csv_path = os.path.join(
            LOG_DIR,
            f"{controller_name}_episode_{episode_id}_{timestamp}.csv"
        )
        
        # Initialize data storage
        self.metrics = []
        self.vehicles_data = []  # Per-vehicle data
        
        # Current state
        self.current_time = 0.0
        self.last_log_time = 0.0
    
    def log_vehicle(self, vehicle):
        """
        Log vehicle data when it exits.
        
        Args:
            vehicle: Vehicle instance
        """
        if vehicle.has_exited and vehicle.time_exit_intersection:
            waiting_time = vehicle.waiting_time
            total_time = vehicle.time_exit_intersection - vehicle.spawn_time
            
            self.vehicles_data.append({
                'vehicle_id': vehicle.vehicle_id,
                'direction': vehicle.direction,
                'spawn_time': vehicle.spawn_time,
                'time_enter_queue': vehicle.time_enter_queue or vehicle.spawn_time,
                'time_exit_intersection': vehicle.time_exit_intersection,
                'waiting_time': waiting_time,
                'total_time': total_time
            })
    
    def log_step(self, current_time, vehicles, signal_state, throughput):
        """
        Log metrics at each time step.
        
        Args:
            current_time: Current simulation time
            vehicles: List of vehicles
            signal_state: Current signal state dict
            throughput: Cumulative throughput from environment
        """
        self.current_time = current_time
        
        # Only log at specified intervals
        if current_time - self.last_log_time < METRICS_LOG_INTERVAL:
            return
        
        # Count waiting vehicles (queue length) - vehicles stopped near stop line
        waiting_vehicles = [v for v in vehicles if v.is_waiting and not v.has_exited]
        queue_length = len(waiting_vehicles)
        
        # Count vehicles by direction
        ns_vehicles = sum(1 for v in vehicles if v.direction in ['N', 'S'] and not v.has_exited)
        ew_vehicles = sum(1 for v in vehicles if v.direction in ['E', 'W'] and not v.has_exited)
        
        # Calculate average waiting time for current vehicles
        waiting_times = [v.waiting_time for v in vehicles if not v.has_exited]
        avg_waiting_time = sum(waiting_times) / len(waiting_times) if waiting_times else 0.0
        
        # Use throughput from environment (cumulative)
        self.metrics.append({
            'time': current_time,
            'queue_length': queue_length,
            'ns_vehicles': ns_vehicles,
            'ew_vehicles': ew_vehicles,
            'avg_waiting_time': avg_waiting_time,
            'throughput': throughput,  # Use environment's cumulative throughput
            'phase': signal_state.get('phase', ''),
            'signal_state': signal_state.get('state', '')
        })
        
        self.last_log_time = current_time
    
    def save(self):
        """Save metrics to CSV file."""
        # Save step-by-step metrics
        if self.metrics:
            with open(self.csv_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=self.metrics[0].keys())
                writer.writeheader()
                writer.writerows(self.metrics)
        
        # Save vehicle-level data
        vehicle_csv_path = self.csv_path.replace('.csv', '_vehicles.csv')
        if self.vehicles_data:
            with open(vehicle_csv_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=self.vehicles_data[0].keys())
                writer.writeheader()
                writer.writerows(self.vehicles_data)
        
        return self.csv_path
    
    def get_summary(self):
        """
        Get summary statistics.
        
        Returns:
            dict: Summary metrics
        """
        if not self.vehicles_data:
            return {
                'avg_waiting_time': 0.0,
                'max_waiting_time': 0.0,
                'total_throughput': 0,
                'avg_queue_length': 0.0,
                'max_queue_length': 0
            }
        
        waiting_times = [v['waiting_time'] for v in self.vehicles_data]
        queue_lengths = [m['queue_length'] for m in self.metrics] if self.metrics else [0]
        
        return {
            'avg_waiting_time': sum(waiting_times) / len(waiting_times) if waiting_times else 0.0,
            'max_waiting_time': max(waiting_times) if waiting_times else 0.0,
            'total_throughput': len(self.vehicles_data),
            'avg_queue_length': sum(queue_lengths) / len(queue_lengths) if queue_lengths else 0.0,
            'max_queue_length': max(queue_lengths) if queue_lengths else 0
        }

