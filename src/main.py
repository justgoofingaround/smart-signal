"""
Main entrypoint for traffic signal control simulation.
"""

import argparse
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
import numpy as np
from src.sim.env import TrafficEnvironment
from src.agent.fixed_time import FixedTimeController
from src.agent.adaptive_agentic import AgenticAdaptiveController
from src.metrics.logger import MetricsLogger
from src.metrics.plots import generate_system_architecture, generate_agent_loop, generate_intersection_layout
from src.config import FPS


def check_opencv():
    """Check if OpenCV is available."""
    try:
        import cv2
        return True
    except ImportError:
        print("ERROR: opencv-python is not installed.")
        print("Please install it using: pip install opencv-python")
        return False


def main():
    """Main simulation loop."""
    parser = argparse.ArgumentParser(description="Agentic AI Traffic Signal Control Simulation")
    parser.add_argument(
        "--controller",
        type=str,
        choices=['fixed', 'agentic'],
        default='agentic',
        help="Controller type: 'fixed' or 'agentic'"
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=None,
        help="Simulation duration in seconds (None for infinite)"
    )
    
    args = parser.parse_args()
    
    # Check OpenCV for agentic controller
    if args.controller == 'agentic':
        if not check_opencv():
            sys.exit(1)
    
    # Generate architecture diagrams on first run
    if not os.path.exists("assets_out/system_architecture.png"):
        print("Generating system architecture diagram...")
        generate_system_architecture()
    
    if not os.path.exists("assets_out/agent_loop.png"):
        print("Generating agent loop diagram...")
        generate_agent_loop()
    
    if not os.path.exists("assets_out/intersection_layout.png"):
        print("Generating intersection layout diagram...")
        generate_intersection_layout()
    
    # Create controller
    if args.controller == 'fixed':
        controller = FixedTimeController()
        controller_name = 'fixed'
        print("Using Fixed-Time Controller")
    else:
        controller = AgenticAdaptiveController()
        controller_name = 'agentic'
        print("Using Agentic Adaptive Controller")
    
    # Create environment
    env = TrafficEnvironment(controller)
    
    # Create metrics logger
    logger = MetricsLogger(controller_name, 0)
    
    # Main loop
    start_time = pygame.time.get_ticks() / 1000.0
    frame_array = None
    
    print("\nControls:")
    print("  ESC - Exit simulation")
    print("  S   - Save screenshot to assets_out/camera_detection.png")
    print("\nStarting simulation...\n")
    
    while env.running:
        current_time = pygame.time.get_ticks() / 1000.0 - start_time
        
        # Check duration limit
        if args.duration and current_time >= args.duration:
            print(f"\nSimulation duration ({args.duration}s) reached.")
            break
        
        dt = env.clock.tick(FPS) / 1000.0
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                env.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    env.running = False
                elif event.key == pygame.K_s:
                    # Save screenshot with detection overlay
                    if controller_name == 'agentic' and hasattr(controller, 'get_detection_overlay'):
                        overlay = controller.get_detection_overlay()
                        env.draw(overlay)
                    else:
                        env.draw()
                    pygame.image.save(env.screen, "assets_out/camera_detection.png")
                    print("Screenshot saved to assets_out/camera_detection.png")
        
        # Update environment
        env.update(dt)
        
        # Log metrics
        signal_state = env.get_signal_state()
        logger.log_step(current_time, env.get_vehicles(), signal_state, env.throughput)
        
        # Log vehicles that exited
        for vehicle in env.get_vehicles():
            if vehicle.has_exited:
                logger.log_vehicle(vehicle)
        
        # Draw base scene first
        env.draw()
        
        # For agentic controller, capture frame and get detection overlay
        detection_overlay = None
        if controller_name == 'agentic' and hasattr(controller, 'set_frame'):
            # Get frame array from pygame surface (after drawing)
            frame_array = env.get_frame_array()
            controller.set_frame(frame_array)
            detection_overlay = controller.get_detection_overlay()
            # Draw overlay on top
            if detection_overlay is not None:
                env.screen.blit(detection_overlay, (0, 0))
        pygame.display.flip()
    
    # Save metrics
    csv_path = logger.save()
    summary = logger.get_summary()
    
    print("\n" + "="*60)
    print("SIMULATION SUMMARY")
    print("="*60)
    print(f"Controller: {controller_name}")
    print(f"Duration: {current_time:.2f} seconds")
    print(f"Average Waiting Time: {summary['avg_waiting_time']:.2f} seconds")
    print(f"Max Waiting Time: {summary['max_waiting_time']:.2f} seconds")
    print(f"Total Throughput: {summary['total_throughput']} vehicles")
    print(f"Average Queue Length: {summary['avg_queue_length']:.2f} vehicles")
    print(f"Max Queue Length: {summary['max_queue_length']} vehicles")
    print(f"Metrics saved to: {csv_path}")
    print("="*60)
    
    pygame.quit()


if __name__ == "__main__":
    main()

