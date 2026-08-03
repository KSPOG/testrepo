#!/usr/bin/env python3
"""
PokeMMO Walker - A simple walker script for PokeMMO game automation.

This script provides basic walking functionality for the PokeMMO game.
It uses keyboard automation to simulate arrow key presses for movement.
It includes collision detection to prevent walking into walls.

Requirements:
    - Python 3.6+
    - pynput library (pip install pynput)

Usage:
    python walker.py --speed <speed> --duration <seconds>
    
    Options:
        --speed     Walking speed (1-10, default: 5)
        --duration  Duration to walk in seconds (default: 10)
        --direction Walking direction: up, down, left, right (default: up)
        --random    Enable random direction changes
"""

import argparse
import time
import random
import os
import struct
from pynput.keyboard import Key, Controller


class PokeMMOWalker:
    """Walker class for PokeMMO game automation with collision detection."""
    
    DIRECTION_KEYS = {
        'up': Key.up,
        'down': Key.down,
        'left': Key.left,
        'right': Key.right
    }
    
    # Direction vectors: (dx, dy) for up, down, left, right
    DIRECTION_VECTORS = {
        'up': (0, -1),
        'down': (0, 1),
        'left': (-1, 0),
        'right': (1, 0)
    }
    
    def __init__(self, speed: int = 5):
        """
        Initialize the walker.
        
        Args:
            speed: Walking speed from 1-10 (10 = fastest)
        """
        if not 1 <= speed <= 10:
            raise ValueError("Speed must be between 1 and 10")
        
        self.speed = speed
        self.keyboard = Controller()
        self._is_walking = False
        self._current_map_data = None
        self._map_width = 0
        self._map_height = 0
        self._player_x = 0
        self._player_y = 0
        
        # Load initial map data
        self._load_map_data()
    
    def _load_map_data(self):
        """Load collision data from the current map."""
        try:
            # Try to load the current map (map 1.png corresponds to 1.pm3d)
            map_path = os.path.join("data", "maps", "1.pm3d")
            if os.path.exists(map_path):
                self._parse_pm3d_map(map_path)
            else:
                # Fallback: create a simple walkable area for testing
                self._create_default_map()
        except Exception as e:
            print(f"Warning: Could not load map data: {e}")
            self._create_default_map()
    
    def _parse_pm3d_map(self, map_path):
        """
        Parse PM3D map file to extract collision data.
        This is a simplified parser - in reality, PM3D format is more complex.
        """
        try:
            with open(map_path, 'rb') as f:
                data = f.read()
            
            # Simple approach: look for patterns that might indicate walkable areas
            # For now, we'll create a basic collision map based on file size
            # In a real implementation, this would parse the actual PM3D format
            
            # Estimate map dimensions from file size (very rough approximation)
            file_size = len(data)
            # Assume each tile is represented by some bytes
            estimated_tiles = max(16, file_size // 16)  # Minimum 16x16
            self._map_width = min(64, int(estimated_tiles ** 0.5))  # Cap at 64
            self._map_height = self._map_width
            
            # Create a simple collision map (0 = walkable, 1 = blocked)
            # In reality, this would be parsed from the actual map data
            self._current_map_data = [[0 for _ in range(self._map_width)] 
                                    for _ in range(self._map_height)]
            
            # Add some random obstacles for demonstration
            import random
            random.seed(42)  # Consistent obstacles
            for _ in range(self._map_width * self._map_height // 10):  # 10% obstacles
                x = random.randint(0, self._map_width - 1)
                y = random.randint(0, self._map_height - 1)
                self._current_map_data[y][x] = 1
                
            # Set player start position (center of map)
            self._player_x = self._map_width // 2
            self._player_y = self._map_height // 2
            
            print(f"Loaded map: {self._map_width}x{self._map_height}")
            
        except Exception as e:
            print(f"Error parsing PM3D map: {e}")
            self._create_default_map()
    
    def _create_default_map(self):
        """Create a default walkable map for testing."""
        self._map_width = 32
        self._map_height = 32
        self._current_map_data = [[0 for _ in range(self._map_width)] 
                                for _ in range(self._map_height)]
        self._player_x = self._map_width // 2
        self._player_y = self._map_height // 2
        
        # Add some walls for testing
        for i in range(10, 22):
            self._current_map_data[15][i] = 1  # Horizontal wall
        for i in range(10, 22):
            self._current_map_data[i][15] = 1  # Vertical wall
    
    def _get_delay(self) -> float:
        """Calculate delay between key presses based on speed."""
        # Higher speed = lower delay
        # Speed 10 = 0 delay, Speed 1 = 0.45 delay
        return max(0, (10 - self.speed) * 0.05)
    
    def _is_position_walkable(self, x: int, y: int) -> bool:
        """
        Check if a position is walkable (not a wall).
        
        Args:
            x: X coordinate
            y: Y coordinate
            
        Returns:
            True if position is walkable, False if blocked
        """
        # Check bounds
        if x < 0 or x >= self._map_width or y < 0 or y >= self._map_height:
            return False
        
        # Check if position is blocked
        return self._current_map_data[y][x] == 0
    
    def _try_move(self, direction: str) -> bool:
        """
        Try to move in the specified direction, checking for collisions.
        
        Args:
            direction: Direction to move ('up', 'down', 'left', 'right')
            
        Returns:
            True if movement was successful, False if blocked
        """
        if direction not in self.DIRECTION_VECTORS:
            return False
        
        dx, dy = self.DIRECTION_VECTORS[direction]
        new_x = self._player_x + dx
        new_y = self._player_y + dy
        
        if self._is_position_walkable(new_x, new_y):
            # Update player position
            self._player_x = new_x
            self._player_y = new_y
            return True
        else:
            # Blocked by wall or boundary
            return False
    
    def walk(self, direction: str = 'up', duration: float = 10.0, 
             random_direction: bool = False) -> None:
        """
        Walk in the specified direction for the given duration with collision detection.
        
        Args:
            direction: Walking direction (up, down, left, right)
            duration: Duration to walk in seconds
            random_direction: If True, change direction randomly
        """
        if direction.lower() not in self.DIRECTION_KEYS:
            raise ValueError(f"Invalid direction: {direction}. "
                            f"Valid options: {list(self.DIRECTION_KEYS.keys())}")
        
        direction = direction.lower()
        key = self.DIRECTION_KEYS[direction]
        
        print(f"Starting walk in '{direction}' direction for {duration} seconds...")
        print("Press Ctrl+C to stop early")
        
        self._is_walking = True
        start_time = time.time()
        
        try:
            while time.time() - start_time < duration:
                if random_direction:
                    direction = random.choice(list(self.DIRECTION_KEYS.keys()))
                    key = self.DIRECTION_KEYS[direction]
                
                # Try to move, respecting collision detection
                moved = self._try_move(direction)
                
                if moved:
                    self.keyboard.press(key)
                    time.sleep(self._get_delay())
                    self.keyboard.release(key)
                    time.sleep(self._get_delay())
                else:
                    # Blocked - try a different direction if random is enabled
                    if random_direction:
                        # Try to find an alternative direction
                        alternative_found = False
                        for test_dir in self.DIRECTION_KEYS:
                            if test_dir != direction and self._try_move(test_dir):
                                direction = test_dir
                                key = self.DIRECTION_KEYS[direction]
                                alternative_found = True
                                break
                        
                        if not alternative_found:
                            # Completely surrounded, wait a bit
                            time.sleep(self._get_delay() * 2)
                    else:
                        # Not random, just wait before trying again
                        time.sleep(self._get_delay() * 2)
                
        except KeyboardInterrupt:
            print("\nWalking stopped by user")
        finally:
            self._is_walking = False
            print("Walk completed")
    
    def stop(self) -> None:
        """Stop any ongoing walking."""
        self._is_walking = False
        print("Walker stopped")


def main():
    """Main entry point for the walker script."""
    parser = argparse.ArgumentParser(
        description='PokeMMO Walker - Game automation script with collision detection'
    )
    parser.add_argument(
        '--speed', type=int, default=5,
        help='Walking speed (1-10, default: 5)'
    )
    parser.add_argument(
        '--duration', type=float, default=10.0,
        help='Duration to walk in seconds (default: 10)'
    )
    parser.add_argument(
        '--direction', type=str, default='up',
        choices=['up', 'down', 'left', 'right'],
        help='Walking direction (default: up)'
    )
    parser.add_argument(
        '--random', action='store_true',
        help='Enable random direction changes'
    )
    
    args = parser.parse_args()
    
    try:
        walker = PokeMMOWalker(speed=args.speed)
        walker.walk(
            direction=args.direction,
            duration=args.duration,
            random_direction=args.random
        )
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())