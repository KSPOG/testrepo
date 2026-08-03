#!/usr/bin/env python3
"""
PokeMMO Walker - A simple walker script for PokeMMO game automation.

This script provides basic walking functionality for the PokeMMO game.
It uses keyboard automation to simulate arrow key presses for movement.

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
from pynput.keyboard import Key, Controller


class PokeMMOWalker:
    """Walker class for PokeMMO game automation."""
    
    DIRECTION_KEYS = {
        'up': Key.up,
        'down': Key.down,
        'left': Key.left,
        'right': Key.right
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
    
    def _get_delay(self) -> float:
        """Calculate delay between key presses based on speed."""
        # Higher speed = lower delay
        # Speed 10 = 0 delay, Speed 1 = 0.45 delay
        return max(0, (10 - self.speed) * 0.05)
    
    def walk(self, direction: str = 'up', duration: float = 10.0, 
             random_direction: bool = False) -> None:
        """
        Walk in the specified direction for the given duration.
        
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
                
                self.keyboard.press(key)
                time.sleep(self._get_delay())
                self.keyboard.release(key)
                time.sleep(self._get_delay())
                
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
        description='PokeMMO Walker - Game automation script'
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