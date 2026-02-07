"""
Vision-based vehicle detection using classical computer vision.
No deep learning - uses thresholding, morphology, and contour detection.
"""

import cv2
import numpy as np
import pygame
import os
from datetime import datetime
from src.config import (
    INTERSECTION_CENTER_X, INTERSECTION_CENTER_Y, STOP_LINE_OFFSET,
    CAMERA_ROI_NS_WIDTH, CAMERA_ROI_NS_HEIGHT,
    CAMERA_ROI_EW_WIDTH, CAMERA_ROI_EW_HEIGHT,
    ROI_OFFSET_FROM_STOP, THRESHOLD_VALUE, USE_MORPHOLOGY,
    MORPH_KERNEL_SIZE, MIN_CONTOUR_AREA,
    CONTOUR_COLOR, ROI_COLOR, WINDOW_WIDTH, WINDOW_HEIGHT, DEBUG,
    VEHICLE_COLORS, VEHICLE_WIDTH, VEHICLE_HEIGHT
)


class VisionDetector:
    """Classical vision-based vehicle detector."""
    
    def __init__(self):
        """Initialize vision detector with ROI definitions."""
        from src.config import ROAD_WIDTH
        
        # ROI should cover the full road width plus margin to ensure all lanes are captured
        # For NS direction: ROI width should span the full road width
        roi_ns_x = INTERSECTION_CENTER_X - ROAD_WIDTH // 2 - 10  # Start before road edge with margin
        roi_ns_width = ROAD_WIDTH + 20  # Cover full road width + margin on both sides
        
        # For EW direction: ROI height should span the full road width
        roi_ew_y = INTERSECTION_CENTER_Y - ROAD_WIDTH // 2 - 10  # Start before road edge with margin
        roi_ew_height = ROAD_WIDTH + 20  # Cover full road height + margin on both sides
        
        # Define ROI rectangles for North-South and East-West directions
        # NS ROI: near stop lines for North and South - covers ALL lanes
        self.roi_ns = {
            'north': pygame.Rect(
                roi_ns_x,
                INTERSECTION_CENTER_Y - STOP_LINE_OFFSET - CAMERA_ROI_NS_HEIGHT - ROI_OFFSET_FROM_STOP,
                roi_ns_width,
                CAMERA_ROI_NS_HEIGHT
            ),
            'south': pygame.Rect(
                roi_ns_x,
                INTERSECTION_CENTER_Y + STOP_LINE_OFFSET + ROI_OFFSET_FROM_STOP,
                roi_ns_width,
                CAMERA_ROI_NS_HEIGHT
            )
        }
        
        # EW ROI: near stop lines for East and West - covers ALL lanes
        self.roi_ew = {
            'east': pygame.Rect(
                INTERSECTION_CENTER_X + STOP_LINE_OFFSET + ROI_OFFSET_FROM_STOP,
                roi_ew_y,
                CAMERA_ROI_EW_WIDTH,
                roi_ew_height
            ),
            'west': pygame.Rect(
                INTERSECTION_CENTER_X - STOP_LINE_OFFSET - CAMERA_ROI_EW_WIDTH - ROI_OFFSET_FROM_STOP,
                roi_ew_y,
                CAMERA_ROI_EW_WIDTH,
                roi_ew_height
            )
        }
        
        # Debug logging
        self.debug_log_enabled = DEBUG
        self.debug_log_file = None
        self.debug_image_dir = None
        self.detection_count = 0
        self.save_debug_images = True  # Save ROI images for first few detections
        if self.debug_log_enabled:
            os.makedirs("assets_out/debug", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.debug_log_file = f"assets_out/debug/vision_detection_{timestamp}.txt"
            self.debug_image_dir = f"assets_out/debug/images_{timestamp}"
            os.makedirs(self.debug_image_dir, exist_ok=True)
            print(f"[DEBUG] Vision detection log: {self.debug_log_file}")
            with open(self.debug_log_file, 'w') as f:
                f.write("=== Vision Detection Debug Log ===\n")
                f.write(f"Timestamp: {timestamp}\n")
                f.write(f"Frame Size: {WINDOW_WIDTH}x{WINDOW_HEIGHT}\n")
                f.write(f"Threshold Value: {THRESHOLD_VALUE}\n")
                f.write(f"Min Contour Area: {MIN_CONTOUR_AREA}\n")
                f.write(f"Use Morphology: {USE_MORPHOLOGY}\n")
                f.write(f"Morph Kernel Size: {MORPH_KERNEL_SIZE}\n")
                f.write(f"ROI NS: {CAMERA_ROI_NS_WIDTH}x{CAMERA_ROI_NS_HEIGHT}\n")
                f.write(f"ROI EW: {CAMERA_ROI_EW_WIDTH}x{CAMERA_ROI_EW_HEIGHT}\n")
                f.write(f"ROI Offset from Stop: {ROI_OFFSET_FROM_STOP}\n")
                f.write(f"Stop Line Offset: {STOP_LINE_OFFSET}\n")
                f.write(f"Intersection Center: ({INTERSECTION_CENTER_X}, {INTERSECTION_CENTER_Y})\n")
                f.write(f"Road Width: {ROAD_WIDTH} (covers {ROAD_WIDTH // 30} lanes)\n")
                f.write("\n=== ROI Definitions ===\n")
                for name, rect in self.roi_ns.items():
                    road_start = INTERSECTION_CENTER_X - ROAD_WIDTH // 2
                    road_end = INTERSECTION_CENTER_X + ROAD_WIDTH // 2
                    f.write(f"NS {name}: x={rect.x}, y={rect.y}, w={rect.width}, h={rect.height} (road spans {road_start} to {road_end})\n")
                for name, rect in self.roi_ew.items():
                    road_start = INTERSECTION_CENTER_Y - ROAD_WIDTH // 2
                    road_end = INTERSECTION_CENTER_Y + ROAD_WIDTH // 2
                    f.write(f"EW {name}: x={rect.x}, y={rect.y}, w={rect.width}, h={rect.height} (road spans {road_start} to {road_end})\n")
                f.write("\n=== Detection Log ===\n")
                f.write("Format: [Detection#] [ROI] [Frame Info] [ROI Stats] [Threshold Stats] [Contours] [Result]\n\n")
    
    def detect_vehicles(self, frame_array):
        """
        Detect vehicles in ROI regions using color-based detection.
        Uses unique vehicle colors per direction for reliable detection.
        
        Args:
            frame_array: numpy array of frame (from pygame surface)
        
        Returns:
            dict: {'NS': count, 'EW': count, 'overlay': pygame.Surface}
        """
        # Log frame info
        if self.debug_log_enabled and self.debug_log_file:
            self.detection_count += 1
            frame_shape = frame_array.shape
            with open(self.debug_log_file, 'a') as f:
                f.write(f"\n--- Detection #{self.detection_count} ---\n")
                f.write(f"Frame Shape: {frame_shape} (HxWxC)\n")
        
        # Convert RGB directly to HSV for color detection (frame_array is RGB)
        frame_hsv = cv2.cvtColor(frame_array, cv2.COLOR_RGB2HSV)
        
        # Create overlay surface
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        
        # Detect in NS ROI (N and S directions)
        ns_count = 0
        for roi_name, roi_rect in self.roi_ns.items():
            # Determine which direction this ROI is for
            if roi_name == 'north':
                # North ROI: detect N direction vehicles (blue)
                count = self._detect_by_color_in_roi(
                    frame_hsv, roi_rect, overlay, f"NS_{roi_name}", 'N'
                )
            else:  # south
                # South ROI: detect S direction vehicles (orange)
                count = self._detect_by_color_in_roi(
                    frame_hsv, roi_rect, overlay, f"NS_{roi_name}", 'S'
                )
            ns_count += count
        
        # Detect in EW ROI (E and W directions)
        ew_count = 0
        for roi_name, roi_rect in self.roi_ew.items():
            # Determine which direction this ROI is for
            if roi_name == 'east':
                # East ROI: detect E direction vehicles (green)
                count = self._detect_by_color_in_roi(
                    frame_hsv, roi_rect, overlay, f"EW_{roi_name}", 'E'
                )
            else:  # west
                # West ROI: detect W direction vehicles (pink)
                count = self._detect_by_color_in_roi(
                    frame_hsv, roi_rect, overlay, f"EW_{roi_name}", 'W'
                )
            ew_count += count
        
        # Log final results
        if self.debug_log_enabled and self.debug_log_file:
            with open(self.debug_log_file, 'a') as f:
                f.write(f"FINAL: NS={ns_count}, EW={ew_count}\n")
        
        return {
            'NS': ns_count,
            'EW': ew_count,
            'overlay': overlay
        }
    
    def _detect_by_color_in_roi(self, hsv_frame, roi_rect, overlay, roi_label="", direction='N'):
        """
        Detect vehicles in a specific ROI using color-based detection.
        
        Args:
            hsv_frame: HSV frame for color detection
            roi_rect: pygame.Rect defining ROI
            overlay: pygame.Surface to draw on
            roi_label: Label for debug logging
            direction: 'N', 'S', 'E', or 'W' to determine which color to detect
        
        Returns:
            int: Number of vehicles detected
        """
        # Get vehicle color for this direction (RGB format from config)
        vehicle_color_rgb = VEHICLE_COLORS.get(direction, (100, 150, 255))
        
        # Convert RGB to HSV for color matching
        # Since frame_array is RGB, we convert RGB directly to HSV
        vehicle_color_rgb_array = np.uint8([[vehicle_color_rgb]])  # Shape: (1, 1, 3)
        vehicle_color_hsv = cv2.cvtColor(vehicle_color_rgb_array, cv2.COLOR_RGB2HSV)[0][0]
        
        # Extract ROI
        x, y, w, h = roi_rect.x, roi_rect.y, roi_rect.width, roi_rect.height
        
        # Clamp ROI to frame bounds
        x = max(0, x)
        y = max(0, y)
        w = min(w, hsv_frame.shape[1] - x)
        h = min(h, hsv_frame.shape[0] - y)
        
        if w <= 0 or h <= 0:
            return 0
        
        roi_hsv = hsv_frame[y:y+h, x:x+w]
        
        if roi_hsv.size == 0:
            return 0
        
        # Define color range for detection (with tolerance)
        # HSV ranges: H (0-179), S (0-255), V (0-255)
        h_val = int(vehicle_color_hsv[0])
        s_val = int(vehicle_color_hsv[1])
        v_val = int(vehicle_color_hsv[2])
        
        # Create color mask with tolerance
        h_tolerance = 15  # Hue tolerance
        s_tolerance = 50  # Saturation tolerance (lower for darker images)
        v_tolerance = 50  # Value tolerance
        
        # Calculate bounds with proper clamping to avoid overflow
        lower_h = max(0, h_val - h_tolerance)
        lower_s = max(0, s_val - s_tolerance)
        lower_v = max(0, v_val - v_tolerance)
        
        upper_h = min(179, h_val + h_tolerance)
        upper_s = min(255, s_val + s_tolerance)
        upper_v = min(255, v_val + v_tolerance)
        
        # Ensure both bounds are uint8 numpy arrays of the same type
        lower_bound = np.array([lower_h, lower_s, lower_v], dtype=np.uint8)
        upper_bound = np.array([upper_h, upper_s, upper_v], dtype=np.uint8)
        
        # Create mask for vehicle color
        color_mask = cv2.inRange(roi_hsv, lower_bound, upper_bound)
        
        # Apply morphology to clean up
        kernel = np.ones((3, 3), np.uint8)
        color_mask = cv2.morphologyEx(color_mask, cv2.MORPH_CLOSE, kernel)
        color_mask = cv2.morphologyEx(color_mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(color_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter contours by size and exclude traffic signal positions
        vehicle_count = 0
        expected_min_area = VEHICLE_WIDTH * VEHICLE_HEIGHT * 0.2  # At least 20% of vehicle size
        expected_max_area = VEHICLE_WIDTH * VEHICLE_HEIGHT * 4.0  # At most 4x vehicle size
        
        # Traffic signal positions (to exclude false positives)
        # Signals are positioned at the four corners of the intersection box
        from src.config import ROAD_WIDTH
        corner_offset = ROAD_WIDTH // 2 - 25
        signal_positions = [
            (INTERSECTION_CENTER_X - corner_offset, INTERSECTION_CENTER_Y - corner_offset),  # North signal (top-left)
            (INTERSECTION_CENTER_X + corner_offset, INTERSECTION_CENTER_Y + corner_offset),  # South signal (bottom-right)
            (INTERSECTION_CENTER_X + corner_offset, INTERSECTION_CENTER_Y - corner_offset),  # East signal (top-right)
            (INTERSECTION_CENTER_X - corner_offset, INTERSECTION_CENTER_Y + corner_offset),  # West signal (bottom-left)
        ]
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < expected_min_area or area > expected_max_area:
                continue
            
            # Get bounding box
            x_box, y_box, w_box, h_box = cv2.boundingRect(contour)
            box_center_x = x + x_box + w_box // 2
            box_center_y = y + y_box + h_box // 2
            
            # Check if this is near a traffic signal (exclude false positives)
            is_near_signal = False
            for sig_x, sig_y in signal_positions:
                distance = np.sqrt((box_center_x - sig_x)**2 + (box_center_y - sig_y)**2)
                if distance < 40:  # Within 40 pixels of signal
                    is_near_signal = True
                    break
            
            if is_near_signal:
                continue
            
            # Check aspect ratio (vehicles are roughly rectangular, not too elongated)
            aspect_ratio = max(w_box, h_box) / max(min(w_box, h_box), 1)
            if aspect_ratio > 4.0:  # Too elongated
                continue
            
            vehicle_count += 1
            
            # Draw bounding box on overlay
            global_x = x + x_box
            global_y = y + y_box
            pygame.draw.rect(
                overlay, CONTOUR_COLOR,
                (global_x, global_y, w_box, h_box),
                2
            )
        
        # Draw ROI rectangle
        pygame.draw.rect(overlay, ROI_COLOR, roi_rect, 2)
        
        # Draw count text
        font = pygame.font.Font(None, 20)
        count_text = font.render(f"Count: {vehicle_count}", True, (255, 255, 0))
        overlay.blit(count_text, (roi_rect.x, roi_rect.y - 20))
        
        # Log detection info
        if self.debug_log_enabled and self.debug_log_file:
            with open(self.debug_log_file, 'a') as f:
                f.write(f"[{roi_label}] Color-based detection for {direction} (RGB={vehicle_color_rgb}, HSV={vehicle_color_hsv})\n")
                f.write(f"[{roi_label}] Found {len(contours)} contours, filtered to {vehicle_count} vehicles\n")
        
        return vehicle_count
    
    def _detect_in_roi(self, gray_frame, roi_rect, overlay, roi_label=""):
        """
        Detect vehicles in a specific ROI.
        
        Args:
            gray_frame: Grayscale frame
            roi_rect: pygame.Rect defining ROI
            overlay: pygame.Surface to draw on
            roi_label: Label for debug logging
        
        Returns:
            tuple: (count, list of bounding boxes)
        """
        # Extract ROI
        x, y, w, h = roi_rect.x, roi_rect.y, roi_rect.width, roi_rect.height
        
        # Clamp ROI to frame bounds to avoid out-of-bounds errors
        x = max(0, x)
        y = max(0, y)
        w = min(w, gray_frame.shape[1] - x)
        h = min(h, gray_frame.shape[0] - y)
        
        # Validate ROI bounds
        if w <= 0 or h <= 0 or x >= gray_frame.shape[1] or y >= gray_frame.shape[0]:
            if self.debug_log_enabled and self.debug_log_file:
                with open(self.debug_log_file, 'a') as f:
                    f.write(f"[{roi_label}] ERROR: ROI out of bounds! x={x}, y={y}, w={w}, h={h}, frame_size={gray_frame.shape}\n")
            return 0, []
        
        roi = gray_frame[y:y+h, x:x+w]
        
        if roi.size == 0:
            if self.debug_log_enabled and self.debug_log_file:
                with open(self.debug_log_file, 'a') as f:
                    f.write(f"[{roi_label}] ERROR: Empty ROI extracted!\n")
            return 0, []
        
        # Log ROI stats
        if self.debug_log_enabled and self.debug_log_file:
            roi_min = np.min(roi)
            roi_max = np.max(roi)
            roi_mean = np.mean(roi)
            roi_std = np.std(roi)
            with open(self.debug_log_file, 'a') as f:
                f.write(f"[{roi_label}] ROI: x={x}, y={y}, w={w}, h={h}, size={roi.shape}\n")
                f.write(f"[{roi_label}] ROI Pixel Range: [{roi_min}, {roi_max}], Mean: {roi_mean:.2f}, Std: {roi_std:.2f}\n")
        
        # Apply adaptive thresholding - vehicles are darker than the road
        # Use adaptive threshold to handle varying lighting
        # Since vehicles are darker (lower pixel values), we want to detect dark regions
        thresh = cv2.adaptiveThreshold(
            roi, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # Log threshold stats
        if self.debug_log_enabled and self.debug_log_file:
            thresh_white = np.sum(thresh == 255)
            thresh_black = np.sum(thresh == 0)
            thresh_total = thresh.size
            white_ratio = thresh_white / thresh_total if thresh_total > 0 else 0
            with open(self.debug_log_file, 'a') as f:
                f.write(f"[{roi_label}] Threshold: adaptive (Gaussian), white_pixels={thresh_white}, black_pixels={thresh_black}, white_ratio={white_ratio:.3f}\n")
            
            # Save debug images (first few detections only to avoid too many files)
            if self.save_debug_images and self.detection_count <= 5 and self.debug_image_dir:
                roi_path = os.path.join(self.debug_image_dir, f"{roi_label}_roi_{self.detection_count}.png")
                thresh_path = os.path.join(self.debug_image_dir, f"{roi_label}_thresh_{self.detection_count}.png")
                cv2.imwrite(roi_path, roi)
                cv2.imwrite(thresh_path, thresh)
        
        # Optional morphology to clean up
        if USE_MORPHOLOGY:
            kernel = np.ones((MORPH_KERNEL_SIZE, MORPH_KERNEL_SIZE), np.uint8)
            thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
            if self.debug_log_enabled and self.debug_log_file:
                thresh_white_after = np.sum(thresh == 255)
                with open(self.debug_log_file, 'a') as f:
                    f.write(f"[{roi_label}] After Morphology: white_pixels={thresh_white_after}\n")
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Log contour info
        if self.debug_log_enabled and self.debug_log_file:
            contour_areas = [cv2.contourArea(c) for c in contours]
            with open(self.debug_log_file, 'a') as f:
                f.write(f"[{roi_label}] Found {len(contours)} contours\n")
                if len(contour_areas) > 0:
                    f.write(f"[{roi_label}] Contour Areas: min={min(contour_areas):.1f}, max={max(contour_areas):.1f}, mean={np.mean(contour_areas):.1f}\n")
                    f.write(f"[{roi_label}] All Areas: {[f'{a:.1f}' for a in sorted(contour_areas, reverse=True)[:10]]}\n")  # Top 10
        
        # Filter by area and count
        vehicle_count = 0
        boxes = []
        
        # Sort contours by area (largest first) to prioritize bigger detections
        contours_sorted = sorted(contours, key=cv2.contourArea, reverse=True)
        
        filtered_out_reasons = {'too_small_area': 0, 'too_small_box': 0, 'too_large_box': 0, 'wrong_aspect': 0}
        
        # Expected vehicle dimensions (from config)
        from src.config import VEHICLE_WIDTH, VEHICLE_HEIGHT
        expected_min_area = VEHICLE_WIDTH * VEHICLE_HEIGHT * 0.3  # At least 30% of vehicle size
        expected_max_area = VEHICLE_WIDTH * VEHICLE_HEIGHT * 3.0  # At most 3x vehicle size
        
        for contour in contours_sorted:
            area = cv2.contourArea(contour)
            if area < MIN_CONTOUR_AREA:
                filtered_out_reasons['too_small_area'] += 1
                continue
            
            # Get bounding box
            x_box, y_box, w_box, h_box = cv2.boundingRect(contour)
            box_area = w_box * h_box
            
            # Filter by expected vehicle size
            if box_area < expected_min_area:
                filtered_out_reasons['too_small_box'] += 1
                continue
            if box_area > expected_max_area:
                filtered_out_reasons['too_large_box'] += 1
                continue
            
            # Filter by aspect ratio (vehicles are roughly rectangular)
            aspect_ratio = max(w_box, h_box) / max(min(w_box, h_box), 1)
            if aspect_ratio > 5.0:  # Too elongated (likely lane marking)
                filtered_out_reasons['wrong_aspect'] += 1
                continue
            
            vehicle_count += 1
            # Convert to global coordinates
            global_x = x + x_box
            global_y = y + y_box
            boxes.append((global_x, global_y, w_box, h_box))
            
            # Draw bounding box on overlay
            pygame.draw.rect(
                overlay, CONTOUR_COLOR,
                (global_x, global_y, w_box, h_box),
                2
            )
        
        # Log filtering results
        if self.debug_log_enabled and self.debug_log_file:
            with open(self.debug_log_file, 'a') as f:
                f.write(f"[{roi_label}] Filtered: too_small_area={filtered_out_reasons['too_small_area']}, too_small_box={filtered_out_reasons['too_small_box']}, too_large_box={filtered_out_reasons['too_large_box']}, wrong_aspect={filtered_out_reasons['wrong_aspect']}\n")
                f.write(f"[{roi_label}] RESULT: Detected {vehicle_count} vehicles\n")
        
        # Draw ROI rectangle
        pygame.draw.rect(overlay, ROI_COLOR, roi_rect, 2)
        
        # Draw count text
        font = pygame.font.Font(None, 20)
        count_text = font.render(f"Count: {vehicle_count}", True, (255, 255, 0))
        overlay.blit(count_text, (roi_rect.x, roi_rect.y - 20))
        
        return vehicle_count, boxes
    
    def get_roi_rects(self):
        """Get all ROI rectangles for visualization."""
        rois = {}
        rois.update(self.roi_ns)
        rois.update(self.roi_ew)
        return rois

