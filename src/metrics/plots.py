"""
Generate plots for report.
"""

import os
import glob
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from src.config import LOG_DIR


def load_metrics_from_logs(log_dir=LOG_DIR):
    """
    Load all metrics CSV files.
    
    Args:
        log_dir: Directory containing log files
    
    Returns:
        dict: {'fixed': DataFrame, 'agentic': DataFrame}
    """
    fixed_files = glob.glob(os.path.join(log_dir, "fixed_*.csv"))
    agentic_files = glob.glob(os.path.join(log_dir, "agentic_*.csv"))
    
    fixed_data = []
    agentic_data = []
    
    for file in fixed_files:
        if '_vehicles.csv' not in file:
            df = pd.read_csv(file)
            fixed_data.append(df)
    
    for file in agentic_files:
        if '_vehicles.csv' not in file:
            df = pd.read_csv(file)
            agentic_data.append(df)
    
    fixed_df = pd.concat(fixed_data, ignore_index=True) if fixed_data else pd.DataFrame()
    agentic_df = pd.concat(agentic_data, ignore_index=True) if agentic_data else pd.DataFrame()
    
    return {'fixed': fixed_df, 'agentic': agentic_df}


def plot_waiting_time_comparison(log_dir=LOG_DIR, output_path="assets_out/waiting_time_comparison.png"):
    """
    Generate waiting time comparison plot.
    
    Args:
        log_dir: Directory containing log files
        output_path: Output file path
    """
    data = load_metrics_from_logs(log_dir)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if not data['fixed'].empty and len(data['fixed']) > 0:
        fixed_avg = data['fixed']['avg_waiting_time'].mean()
        ax.bar(['Fixed-Time'], [fixed_avg], label='Fixed-Time', color='blue', alpha=0.7)
    
    if not data['agentic'].empty and len(data['agentic']) > 0:
        agentic_avg = data['agentic']['avg_waiting_time'].mean()
        ax.bar(['Agentic Adaptive'], [agentic_avg], label='Agentic Adaptive', color='green', alpha=0.7)
    
    if data['fixed'].empty and data['agentic'].empty:
        ax.text(0.5, 0.5, 'No data available.\nRun evaluation first.', 
               ha='center', va='center', transform=ax.transAxes, fontsize=12)
    
    ax.set_ylabel('Average Waiting Time (seconds)', fontsize=12)
    ax.set_title('Average Waiting Time Comparison', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved waiting time comparison plot to {output_path}")


def plot_queue_length_comparison(log_dir=LOG_DIR, output_path="assets_out/queue_length_comparison.png"):
    """
    Generate queue length comparison plot.
    
    Args:
        log_dir: Directory containing log files
        output_path: Output file path
    """
    data = load_metrics_from_logs(log_dir)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if not data['fixed'].empty and len(data['fixed']) > 0:
        fixed_avg = data['fixed']['queue_length'].mean()
        ax.bar(['Fixed-Time'], [fixed_avg], label='Fixed-Time', color='blue', alpha=0.7)
    
    if not data['agentic'].empty and len(data['agentic']) > 0:
        agentic_avg = data['agentic']['queue_length'].mean()
        ax.bar(['Agentic Adaptive'], [agentic_avg], label='Agentic Adaptive', color='green', alpha=0.7)
    
    if data['fixed'].empty and data['agentic'].empty:
        ax.text(0.5, 0.5, 'No data available.\nRun evaluation first.', 
               ha='center', va='center', transform=ax.transAxes, fontsize=12)
    
    ax.set_ylabel('Average Queue Length (vehicles)', fontsize=12)
    ax.set_title('Average Queue Length Comparison', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved queue length comparison plot to {output_path}")


def plot_time_series(log_dir=LOG_DIR, output_path="assets_out/time_series_comparison.png"):
    """
    Generate time series comparison plot.
    
    Args:
        log_dir: Directory containing log files
        output_path: Output file path
    """
    data = load_metrics_from_logs(log_dir)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    if not data['fixed'].empty and len(data['fixed']) > 0:
        ax1.plot(data['fixed']['time'], data['fixed']['queue_length'], 
                label='Fixed-Time', color='blue', alpha=0.7, linewidth=2)
        ax2.plot(data['fixed']['time'], data['fixed']['avg_waiting_time'],
                label='Fixed-Time', color='blue', alpha=0.7, linewidth=2)
    
    if not data['agentic'].empty and len(data['agentic']) > 0:
        ax1.plot(data['agentic']['time'], data['agentic']['queue_length'],
                label='Agentic Adaptive', color='green', alpha=0.7, linewidth=2)
        ax2.plot(data['agentic']['time'], data['agentic']['avg_waiting_time'],
                label='Agentic Adaptive', color='green', alpha=0.7, linewidth=2)
    
    if data['fixed'].empty and data['agentic'].empty:
        ax1.text(0.5, 0.5, 'No data available.\nRun evaluation first.', 
                ha='center', va='center', transform=ax1.transAxes, fontsize=12)
        ax2.text(0.5, 0.5, 'No data available.\nRun evaluation first.', 
                ha='center', va='center', transform=ax2.transAxes, fontsize=12)
    
    ax1.set_ylabel('Queue Length', fontsize=12)
    ax1.set_title('Queue Length Over Time', fontsize=14, fontweight='bold')
    ax1.legend()
    ax1.grid(alpha=0.3)
    
    ax2.set_xlabel('Time (seconds)', fontsize=12)
    ax2.set_ylabel('Average Waiting Time (seconds)', fontsize=12)
    ax2.set_title('Average Waiting Time Over Time', fontsize=14, fontweight='bold')
    ax2.legend()
    ax2.grid(alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved time series comparison plot to {output_path}")


def generate_system_architecture(output_path="assets_out/system_architecture.png"):
    """Generate system architecture diagram."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Title
    ax.text(5, 9.5, 'System Architecture', ha='center', fontsize=16, fontweight='bold')
    
    # Perception module
    perception_box = mpatches.FancyBboxPatch((1, 7), 2, 1, 
                                            boxstyle="round,pad=0.1",
                                            facecolor='lightblue', edgecolor='black', linewidth=2)
    ax.add_patch(perception_box)
    ax.text(2, 7.5, 'Perception\n(Vision)', ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Agent module
    agent_box = mpatches.FancyBboxPatch((4, 7), 2, 1,
                                       boxstyle="round,pad=0.1",
                                       facecolor='lightgreen', edgecolor='black', linewidth=2)
    ax.add_patch(agent_box)
    ax.text(5, 7.5, 'Agent\n(Controller)', ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Action module
    action_box = mpatches.FancyBboxPatch((7, 7), 2, 1,
                                        boxstyle="round,pad=0.1",
                                        facecolor='lightyellow', edgecolor='black', linewidth=2)
    ax.add_patch(action_box)
    ax.text(8, 7.5, 'Action\n(Signal)', ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Environment
    env_box = mpatches.FancyBboxPatch((3, 4), 4, 2,
                                     boxstyle="round,pad=0.1",
                                     facecolor='lightcoral', edgecolor='black', linewidth=2)
    ax.add_patch(env_box)
    ax.text(5, 5, 'Environment\n(Intersection + Vehicles)', ha='center', va='center', 
           fontsize=11, fontweight='bold')
    
    # Metrics
    metrics_box = mpatches.FancyBboxPatch((1, 1), 2, 1,
                                         boxstyle="round,pad=0.1",
                                         facecolor='lightgray', edgecolor='black', linewidth=2)
    ax.add_patch(metrics_box)
    ax.text(2, 1.5, 'Metrics\n(Logger)', ha='center', va='center', fontsize=10, fontweight='bold')
    
    # Arrows
    # Perception -> Agent
    ax.arrow(3, 7.5, 1, 0, head_width=0.15, head_length=0.1, fc='black', ec='black')
    # Agent -> Action
    ax.arrow(6, 7.5, 1, 0, head_width=0.15, head_length=0.1, fc='black', ec='black')
    # Action -> Environment
    ax.arrow(8, 7, 0, -0.8, head_width=0.15, head_length=0.1, fc='black', ec='black')
    # Environment -> Perception
    ax.arrow(3, 5, -1.5, 2, head_width=0.15, head_length=0.1, fc='black', ec='black')
    # Environment -> Metrics
    ax.arrow(3, 4, -1, -2, head_width=0.15, head_length=0.1, fc='black', ec='black')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved system architecture diagram to {output_path}")


def generate_agent_loop(output_path="assets_out/agent_loop.png"):
    """Generate agent perception-decision-action loop diagram."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Title
    ax.text(5, 9.5, 'Agent Perception-Decision-Action Loop', ha='center', 
           fontsize=16, fontweight='bold')
    
    # Circular arrangement
    import numpy as np
    center_x, center_y = 5, 5
    radius = 3
    
    # Positions for 4 steps
    angles = np.linspace(0, 2*np.pi, 5)[:-1]  # 4 positions
    
    steps = [
        ('Observe\n(Camera)', 'lightblue'),
        ('Analyze\n(Count Vehicles)', 'lightgreen'),
        ('Decide\n(Phase + Duration)', 'lightyellow'),
        ('Act\n(Switch Signal)', 'lightcoral')
    ]
    
    boxes = []
    for i, (label, color) in enumerate(steps):
        angle = angles[i] - np.pi/2  # Start from top
        x = center_x + radius * np.cos(angle)
        y = center_y + radius * np.sin(angle)
        
        box = mpatches.FancyBboxPatch((x-0.8, y-0.4), 1.6, 0.8,
                                     boxstyle="round,pad=0.05",
                                     facecolor=color, edgecolor='black', linewidth=2)
        ax.add_patch(box)
        ax.text(x, y, label, ha='center', va='center', fontsize=10, fontweight='bold')
        boxes.append((x, y))
    
    # Draw arrows in circle
    for i in range(len(boxes)):
        x1, y1 = boxes[i]
        x2, y2 = boxes[(i+1) % len(boxes)]
        
        # Calculate arrow position (edge of box)
        dx = x2 - x1
        dy = y2 - y1
        dist = np.sqrt(dx**2 + dy**2)
        dx_norm = dx / dist
        dy_norm = dy / dist
        
        start_x = x1 + dx_norm * 0.8
        start_y = y1 + dy_norm * 0.4
        end_x = x2 - dx_norm * 0.8
        end_y = y2 - dy_norm * 0.4
        
        ax.arrow(start_x, start_y, end_x - start_x, end_y - start_y,
                head_width=0.2, head_length=0.15, fc='black', ec='black', linewidth=2)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved agent loop diagram to {output_path}")


def generate_intersection_layout(output_path="assets_out/intersection_layout.png"):
    """Generate intersection layout schematic."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Title
    ax.text(5, 9.5, 'Intersection Layout', ha='center', fontsize=16, fontweight='bold')
    
    # Draw intersection
    center_x, center_y = 5, 5
    road_width = 2
    
    # Vertical road (North-South)
    vertical_road = mpatches.Rectangle((center_x - road_width/2, 0), road_width, 10,
                                       facecolor='gray', edgecolor='black', linewidth=2)
    ax.add_patch(vertical_road)
    
    # Horizontal road (East-West)
    horizontal_road = mpatches.Rectangle((0, center_y - road_width/2), 10, road_width,
                                        facecolor='gray', edgecolor='black', linewidth=2)
    ax.add_patch(horizontal_road)
    
    # Stop lines
    stop_line_length = 1.5
    # North
    ax.plot([center_x - stop_line_length/2, center_x + stop_line_length/2],
            [center_y - 0.5, center_y - 0.5], 'w-', linewidth=3)
    # South
    ax.plot([center_x - stop_line_length/2, center_x + stop_line_length/2],
            [center_y + 0.5, center_y + 0.5], 'w-', linewidth=3)
    # East
    ax.plot([center_x + 0.5, center_x + 0.5],
            [center_y - stop_line_length/2, center_y + stop_line_length/2], 'w-', linewidth=3)
    # West
    ax.plot([center_x - 0.5, center_x - 0.5],
            [center_y - stop_line_length/2, center_y + stop_line_length/2], 'w-', linewidth=3)
    
    # Direction labels
    ax.text(center_x, 1, 'N', ha='center', va='center', fontsize=20, fontweight='bold', color='white')
    ax.text(center_x, 9, 'S', ha='center', va='center', fontsize=20, fontweight='bold', color='white')
    ax.text(9, center_y, 'E', ha='center', va='center', fontsize=20, fontweight='bold', color='white')
    ax.text(1, center_y, 'W', ha='center', va='center', fontsize=20, fontweight='bold', color='white')
    
    # ROI indicators
    roi_size = 0.3
    # North ROI
    roi_n = mpatches.Rectangle((center_x - roi_size, center_y - 1.2), roi_size*2, roi_size,
                               facecolor='red', edgecolor='yellow', linewidth=2, alpha=0.5)
    ax.add_patch(roi_n)
    ax.text(center_x, center_y - 1.5, 'ROI', ha='center', fontsize=8, color='yellow')
    
    # South ROI
    roi_s = mpatches.Rectangle((center_x - roi_size, center_y + 0.7), roi_size*2, roi_size,
                               facecolor='red', edgecolor='yellow', linewidth=2, alpha=0.5)
    ax.add_patch(roi_s)
    ax.text(center_x, center_y + 1.0, 'ROI', ha='center', fontsize=8, color='yellow')
    
    # East ROI
    roi_e = mpatches.Rectangle((center_x + 0.7, center_y - roi_size), roi_size, roi_size*2,
                               facecolor='red', edgecolor='yellow', linewidth=2, alpha=0.5)
    ax.add_patch(roi_e)
    ax.text(center_x + 1.2, center_y, 'ROI', ha='center', fontsize=8, color='yellow', rotation=90)
    
    # West ROI
    roi_w = mpatches.Rectangle((center_x - 1.0, center_y - roi_size), roi_size, roi_size*2,
                               facecolor='red', edgecolor='yellow', linewidth=2, alpha=0.5)
    ax.add_patch(roi_w)
    ax.text(center_x - 1.5, center_y, 'ROI', ha='center', fontsize=8, color='yellow', rotation=90)
    
    # Legend
    legend_elements = [
        mpatches.Patch(facecolor='gray', edgecolor='black', label='Road'),
        mpatches.Patch(facecolor='red', edgecolor='yellow', alpha=0.5, label='Camera ROI'),
        mpatches.Patch(facecolor='white', edgecolor='white', label='Stop Line')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved intersection layout diagram to {output_path}")


if __name__ == "__main__":
    # Generate all plots
    plot_waiting_time_comparison()
    plot_queue_length_comparison()
    plot_time_series()
    generate_system_architecture()
    generate_agent_loop()
    generate_intersection_layout()

