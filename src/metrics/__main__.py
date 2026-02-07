"""
Entry point for metrics plotting CLI.
"""

from src.metrics.plots import (
    plot_waiting_time_comparison,
    plot_queue_length_comparison,
    plot_time_series,
    generate_system_architecture,
    generate_agent_loop,
    generate_intersection_layout
)
import argparse
import os


def main():
    """Main entry point for plots CLI."""
    parser = argparse.ArgumentParser(description="Generate plots from metrics")
    parser.add_argument(
        "--logdir",
        type=str,
        default="assets_out/logs",
        help="Directory containing log files"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Generate all plots and diagrams"
    )
    
    args = parser.parse_args()
    
    if args.all:
        print("Generating all plots and diagrams...")
        generate_system_architecture()
        generate_agent_loop()
        generate_intersection_layout()
        plot_waiting_time_comparison(log_dir=args.logdir)
        plot_queue_length_comparison(log_dir=args.logdir)
        plot_time_series(log_dir=args.logdir)
        print("\nAll plots generated!")
    else:
        print("Generating comparison plots...")
        plot_waiting_time_comparison(log_dir=args.logdir)
        plot_queue_length_comparison(log_dir=args.logdir)
        plot_time_series(log_dir=args.logdir)
        print("\nPlots generated!")


if __name__ == "__main__":
    main()

