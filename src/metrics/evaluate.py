"""
Evaluation module for running multiple episodes and comparing controllers.
"""

import json
import os
import argparse
import pygame
import numpy as np
from src.sim.env import TrafficEnvironment
from src.agent.fixed_time import FixedTimeController
from src.agent.adaptive_agentic import AgenticAdaptiveController
from src.metrics.logger import MetricsLogger
from src.config import FPS


def run_episode(controller, controller_name, episode_id, duration=60.0):
    """
    Run a single simulation episode.
    
    Args:
        controller: Controller instance
        controller_name: Name of controller
        episode_id: Episode identifier
        duration: Episode duration in seconds
    
    Returns:
        dict: Summary metrics
    """
    # Initialize pygame
    pygame.init()
    screen = pygame.display.set_mode((900, 600))
    pygame.display.set_caption(f"{controller_name} - Episode {episode_id}")
    clock = pygame.time.Clock()
    
    # Create environment
    env = TrafficEnvironment(controller)
    
    # Create metrics logger
    logger = MetricsLogger(controller_name, episode_id)
    
    # For agentic controller, need to pass frame
    if controller_name == 'agentic':
        frame_array = None
    
    running = True
    start_time = pygame.time.get_ticks() / 1000.0
    
    while running:
        current_time = pygame.time.get_ticks() / 1000.0 - start_time
        
        if current_time >= duration:
            running = False
            break
        
        dt = clock.tick(FPS) / 1000.0
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        # Update environment
        env.update(dt)
        
        # For agentic controller, update frame
        if controller_name == 'agentic' and hasattr(controller, 'set_frame'):
            frame_array = env.get_frame_array()
            controller.set_frame(frame_array)
            detection_overlay = controller.get_detection_overlay()
        else:
            detection_overlay = None
        
        # Log metrics
        signal_state = env.get_signal_state()
        logger.log_step(current_time, env.get_vehicles(), signal_state, env.throughput)
        
        # Log vehicles that exited
        for vehicle in env.get_vehicles():
            if vehicle.has_exited:
                logger.log_vehicle(vehicle)
        
        # Draw
        env.draw(detection_overlay)
        pygame.display.flip()
    
    pygame.quit()
    
    # Save logs
    logger.save()
    
    # Get summary
    summary = logger.get_summary()
    summary['episode_id'] = episode_id
    summary['controller'] = controller_name
    
    return summary


def evaluate_controllers(episodes=5, duration=60.0, output_path="assets_out/summary.json"):
    """
    Run evaluation episodes for both controllers.
    
    Args:
        episodes: Number of episodes per controller
        duration: Duration of each episode in seconds
        output_path: Path to save summary JSON
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    results = {
        'fixed': [],
        'agentic': []
    }
    
    print(f"Running {episodes} episodes for Fixed-Time controller...")
    for i in range(episodes):
        print(f"  Episode {i+1}/{episodes}")
        controller = FixedTimeController()
        summary = run_episode(controller, 'fixed', i, duration)
        results['fixed'].append(summary)
    
    print(f"\nRunning {episodes} episodes for Agentic Adaptive controller...")
    for i in range(episodes):
        print(f"  Episode {i+1}/{episodes}")
        controller = AgenticAdaptiveController()
        summary = run_episode(controller, 'agentic', i, duration)
        results['agentic'].append(summary)
    
    # Calculate averages
    summary_stats = {
        'fixed': {
            'avg_waiting_time': np.mean([r['avg_waiting_time'] for r in results['fixed']]),
            'max_waiting_time': np.mean([r['max_waiting_time'] for r in results['fixed']]),
            'total_throughput': np.mean([r['total_throughput'] for r in results['fixed']]),
            'avg_queue_length': np.mean([r['avg_queue_length'] for r in results['fixed']]),
            'max_queue_length': np.mean([r['max_queue_length'] for r in results['fixed']])
        },
        'agentic': {
            'avg_waiting_time': np.mean([r['avg_waiting_time'] for r in results['agentic']]),
            'max_waiting_time': np.mean([r['max_waiting_time'] for r in results['agentic']]),
            'total_throughput': np.mean([r['total_throughput'] for r in results['agentic']]),
            'avg_queue_length': np.mean([r['avg_queue_length'] for r in results['agentic']]),
            'max_queue_length': np.mean([r['max_queue_length'] for r in results['agentic']])
        }
    }
    
    # Save results
    output_data = {
        'episodes': results,
        'summary': summary_stats
    }
    
    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    # Print summary table
    print("\n" + "="*60)
    print("EVALUATION SUMMARY")
    print("="*60)
    print(f"{'Metric':<25} {'Fixed-Time':<20} {'Agentic':<20}")
    print("-"*60)
    print(f"{'Avg Waiting Time (s)':<25} {summary_stats['fixed']['avg_waiting_time']:<20.2f} {summary_stats['agentic']['avg_waiting_time']:<20.2f}")
    print(f"{'Max Waiting Time (s)':<25} {summary_stats['fixed']['max_waiting_time']:<20.2f} {summary_stats['agentic']['max_waiting_time']:<20.2f}")
    print(f"{'Avg Throughput':<25} {summary_stats['fixed']['total_throughput']:<20.2f} {summary_stats['agentic']['total_throughput']:<20.2f}")
    print(f"{'Avg Queue Length':<25} {summary_stats['fixed']['avg_queue_length']:<20.2f} {summary_stats['agentic']['avg_queue_length']:<20.2f}")
    print(f"{'Max Queue Length':<25} {summary_stats['fixed']['max_queue_length']:<20.2f} {summary_stats['agentic']['max_queue_length']:<20.2f}")
    print("="*60)
    print(f"\nResults saved to {output_path}")
    
    return output_data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate traffic signal controllers")
    parser.add_argument("--episodes", type=int, default=5, help="Number of episodes per controller")
    parser.add_argument("--duration", type=float, default=60.0, help="Episode duration in seconds")
    parser.add_argument("--out", type=str, default="assets_out/summary.json", help="Output JSON path")
    
    args = parser.parse_args()
    
    evaluate_controllers(episodes=args.episodes, duration=args.duration, output_path=args.out)

