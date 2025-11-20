"""Advanced image processing for mixing analysis - Adapted from research code."""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ImageProcessor:
    """
    Advanced image processing for microfluidic mixing analysis.
    
    Based on intensity and sigma calculations for quantifying mixing efficiency.
    """
    
    # Default region names for mixing analysis
    DEFAULT_REGIONS = ['unmix', 'CS1', 'CI1', 'CS2', 'CI2', 'CS3', 'CI3', 'CS4', 'mix']
    
    # RGB to grayscale weights (from research)
    RGB_WEIGHTS = (0.241, 0.691, 0.068)
    
    def __init__(self):
        """Initialize image processor."""
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def rotate_image(self, image: np.ndarray, angle: float) -> np.ndarray:
        """
        Rotate image by specified angle.
        
        Args:
            image: Input image
            angle: Rotation angle in degrees
            
        Returns:
            Rotated image
        """
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(
            image, M, (w, h),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REPLICATE
        )
        return rotated
    
    def intensity_calculation(
        self,
        image: np.ndarray,
        dic_pos: Dict[str, Tuple[int, int]],
        point: str,
        width: int,
        height: int
    ) -> float:
        """
        Calculate intensity for a specific region using weighted RGB formula.
        
        Args:
            image: RGB image
            dic_pos: Dictionary of region positions
            point: Region name
            width: Region width
            height: Region height
            
        Returns:
            Mean intensity value
        """
        pos_x = int(dic_pos[point][0])
        pos_y = int(dic_pos[point][1])
        
        # Clamp coordinates
        pos_y = max(0, min(pos_y, image.shape[0] - 1))
        pos_x = max(0, min(pos_x, image.shape[1] - 1))
        
        y_end = min(pos_y + height, image.shape[0])
        x_end = min(pos_x + width, image.shape[1])
        
        image_window = image[pos_y:y_end, pos_x:x_end]
        
        if image_window.size == 0:
            return 0.0
        
        h, w = image_window.shape[:2]
        
        # Calculate weighted intensity for each pixel
        intensities = []
        for i in range(h):
            for j in range(w):
                pixel = image_window[i, j]
                # Weighted RGB to intensity: sqrt(0.241*R^2 + 0.691*G^2 + 0.068*B^2)
                intensity = np.sqrt(
                    self.RGB_WEIGHTS[0] * (pixel[0] ** 2) +
                    self.RGB_WEIGHTS[1] * (pixel[1] ** 2) +
                    self.RGB_WEIGHTS[2] * (pixel[2] ** 2)
                )
                intensities.append(intensity)
        
        return float(np.mean(intensities))
    
    def sigma_calculation(
        self,
        image: np.ndarray,
        dic_pos: Dict[str, Tuple[int, int]],
        point: str,
        width: int,
        height: int
    ) -> float:
        """
        Calculate sigma (mixing efficiency) for a specific region.
        
        Sigma formula: σ = 1 - sqrt((1/N) * Σ((I - I_mix)/(I_unmix - I_mix))^2)
        
        Args:
            image: RGB image
            dic_pos: Dictionary of region positions
            point: Region name
            width: Region width
            height: Region height
            
        Returns:
            Sigma value (0-1, where 1 is perfect mixing)
        """
        # Get reference intensities
        I_unmix = self.intensity_calculation(image, dic_pos, "unmix", width, height)
        I_mix = self.intensity_calculation(image, dic_pos, "mix", width, height)
        
        # Avoid division by zero
        if abs(I_unmix - I_mix) < 1e-6:
            return 0.0
        
        pos_x = int(dic_pos[point][0])
        pos_y = int(dic_pos[point][1])
        
        pos_y = max(0, min(pos_y, image.shape[0] - 1))
        pos_x = max(0, min(pos_x, image.shape[1] - 1))
        
        y_end = min(pos_y + height, image.shape[0])
        x_end = min(pos_x + width, image.shape[1])
        
        image_window = image[pos_y:y_end, pos_x:x_end]
        
        if image_window.size == 0:
            return 0.0
        
        h, w = image_window.shape[:2]
        
        # Calculate sigma
        I_sum = 0.0
        N = 0
        
        for i in range(h):
            for j in range(w):
                pixel = image_window[i, j]
                I = np.sqrt(
                    self.RGB_WEIGHTS[0] * (pixel[0] ** 2) +
                    self.RGB_WEIGHTS[1] * (pixel[1] ** 2) +
                    self.RGB_WEIGHTS[2] * (pixel[2] ** 2)
                )
                I_sum += ((I - I_mix) / (I_unmix - I_mix)) ** 2
                N += 1
        
        if N == 0:
            return 0.0
        
        sigma = 1 - np.sqrt((1 / N) * I_sum)
        return float(sigma)
    
    def list_sigma(
        self,
        image: np.ndarray,
        dic_pos: Dict[str, Tuple[int, int]],
        width: int,
        height: int
    ) -> List[float]:
        """
        Calculate sigma for all regions (excluding unmix and mix).
        
        Args:
            image: RGB image
            dic_pos: Dictionary of region positions
            width: Region width
            height: Region height
            
        Returns:
            List of sigma values
        """
        sigmas = []
        # Get all points except first (unmix) and last (mix)
        points = list(dic_pos.keys())[1:-1]
        
        for point in points:
            sigma = self.sigma_calculation(image, dic_pos, point, width, height)
            sigmas.append(sigma)
        
        return sigmas
    
    def analyze_mixing_advanced(
        self,
        image_path: str,
        custom_regions: Optional[List[Dict]] = None,
        region_width: int = 9,
        region_height: int = 9,
        angle: float = 0.0
    ) -> Dict:
        """
        Perform advanced mixing analysis on an image.
        
        Args:
            image_path: Path to image file
            custom_regions: List of custom regions with x, y, width, height, name
            region_width: Width of analysis regions (used if custom_regions not provided)
            region_height: Height of analysis regions (used if custom_regions not provided)
            angle: Rotation angle if needed
            
        Returns:
            Dictionary with mixing efficiency, std deviation, and region data
        """
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image from {image_path}")
            
            # Convert BGR to RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Apply rotation if needed
            if abs(angle) > 0.1:
                image = self.rotate_image(image, angle)
            
            # Use custom regions or default positions
            if custom_regions and len(custom_regions) > 0:
                dic_pos = {}
                widths = {}
                heights = {}
                
                for region in custom_regions:
                    name = region.get("name", "unknown")
                    x = region.get("x", 0)
                    y = region.get("y", 0)
                    width = region.get("width", region_width)
                    height = region.get("height", region_height)
                    
                    dic_pos[name] = (x, y)
                    widths[name] = width
                    heights[name] = height
                
                # Calculate sigma for all regions
                region_names = list(dic_pos.keys())
                sigma_values = []
                
                for region in custom_regions[1:-1]:  # Exclude unmix and mix
                    name = region.get("name")
                    width = widths.get(name, region_width)
                    height = heights.get(name, region_height)
                    sigma = self.sigma_calculation(image, dic_pos, name, width, height)
                    sigma_values.append(sigma)
                
            else:
                # Define default region positions (equally spaced vertically)
                h, w = image.shape[:2]
                initial_x = 50
                initial_y = 50
                y_spacing = min(50, h // (len(self.DEFAULT_REGIONS) + 1))
                
                dic_pos = {}
                for i, name in enumerate(self.DEFAULT_REGIONS):
                    x = initial_x
                    y = initial_y + i * y_spacing
                    # Ensure within bounds
                    y = min(y, h - region_height - 10)
                    x = min(x, w - region_width - 10)
                    dic_pos[name] = (x, y)
                
                # Calculate sigma for all regions
                sigma_values = self.list_sigma(image, dic_pos, region_width, region_height)
            
            # Convert to efficiency percentage (sigma * 100)
            region_data = []
            
            if custom_regions and len(custom_regions) > 0:
                for i, region in enumerate(custom_regions[1:-1]):
                    name = region.get("name", f"region_{i}")
                    efficiency = sigma_values[i] * 100
                    region_data.append({
                        "region": name,
                        "efficiency": float(efficiency)
                    })
            else:
                region_names = self.DEFAULT_REGIONS[1:-1]  # Exclude unmix and mix
                for name, sigma in zip(region_names, sigma_values):
                    efficiency = sigma * 100
                    region_data.append({
                        "region": name,
                        "efficiency": float(efficiency)
                    })
            
            # Calculate overall metrics
            mixing_efficiency = float(np.mean(sigma_values) * 100) if sigma_values else 0.0
            std_deviation = float(np.std(sigma_values)) if sigma_values else 0.0
            
            return {
                "mixingEfficiency": mixing_efficiency,
                "stdDeviation": std_deviation,
                "chartData": region_data
            }
            
        except Exception as e:
            self.logger.error(f"Error in mixing analysis: {e}")
            raise
    
    def analyze_frame_from_video(
        self,
        video_path: str,
        frame_number: int = 0
    ) -> Dict:
        """
        Extract a frame from video and analyze mixing.
        
        Args:
            video_path: Path to video file
            frame_number: Frame index to extract
            
        Returns:
            Mixing analysis results
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise IOError(f"Could not open video: {video_path}")
            
            # Get video properties
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            if frame_number >= total_frames:
                frame_number = total_frames - 1
            
            # Set frame position
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = cap.read()
            cap.release()
            
            if not ret:
                raise ValueError(f"Could not read frame {frame_number}")
            
            # Save frame temporarily
            temp_path = f"uploads/temp_frame_{frame_number}.jpg"
            cv2.imwrite(temp_path, frame)
            
            # Analyze the frame
            result = self.analyze_mixing_advanced(temp_path)
            
            # Clean up temp file
            Path(temp_path).unlink(missing_ok=True)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error analyzing video frame: {e}")
            raise
    
    def analyze_piv(self, image_path: str) -> Dict:
        """
        Perform PIV (Particle Image Velocimetry) analysis.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with metrics and visualization data
        """
        try:
            # Load image
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if image is None:
                raise ValueError(f"Could not load image from {image_path}")
            
            h, w = image.shape
            
            # Generate vector field (simplified PIV)
            grid_size = 10
            step_x = w // grid_size
            step_y = h // grid_size
            
            vector_field_data = []
            
            for i in range(grid_size):
                for j in range(grid_size):
                    x = i * step_x
                    y = j * step_y
                    
                    # Calculate gradients for velocity estimation
                    if x < w - 1 and y < h - 1:
                        grad_x = float(image[y, min(x+1, w-1)] - image[y, x])
                        grad_y = float(image[min(y+1, h-1), x] - image[y, x])
                        
                        # Normalize
                        u = grad_x / 255.0 * 0.1
                        v = grad_y / 255.0 * 0.1
                    else:
                        u = 0.0
                        v = 0.0
                    
                    vector_field_data.append({
                        "x": float(x),
                        "y": float(y),
                        "u": u,
                        "v": v
                    })
            
            # Calculate metrics
            velocities = [np.sqrt(p["u"]**2 + p["v"]**2) for p in vector_field_data]
            max_velocity = float(np.max(velocities)) if velocities else 0.0
            avg_vorticity = float(np.mean([abs(p["u"] - p["v"]) for p in vector_field_data]))
            
            return {
                "metrics": {
                    "maxVelocity": max_velocity,
                    "avgVorticity": avg_vorticity
                },
                "visualization": {
                    "vectorFieldData": vector_field_data
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in PIV analysis: {e}")
            raise

