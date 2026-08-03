#!/usr/bin/env python3
"""
Test script for PokeMMOWalker class.
"""

import unittest
import time
from unittest.mock import patch, MagicMock
from walker import PokeMMOWalker


class TestPokeMMOWalker(unittest.TestCase):
    """Test cases for PokeMMOWalker class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.walker = PokeMMOWalker(speed=5)
    
    def test_initialization_valid_speed(self):
        """Test walker initialization with valid speed."""
        walker = PokeMMOWalker(speed=1)
        self.assertEqual(walker.speed, 1)
        
        walker = PokeMMOWalker(speed=10)
        self.assertEqual(walker.speed, 10)
    
    def test_initialization_invalid_speed(self):
        """Test walker initialization with invalid speed."""
        with self.assertRaises(ValueError):
            PokeMMOWalker(speed=0)
        
        with self.assertRaises(ValueError):
            PokeMMOWalker(speed=11)
    
    def test_get_delay(self):
        """Test delay calculation based on speed."""
        # Speed 1 should have highest delay
        walker = PokeMMOWalker(speed=1)
        self.assertEqual(walker._get_delay(), 0.45)
        
        # Speed 10 should have lowest delay
        walker = PokeMMOWalker(speed=10)
        self.assertEqual(walker._get_delay(), 0.0)
        
        # Speed 5 should have medium delay
        walker = PokeMMOWalker(speed=5)
        self.assertEqual(walker._get_delay(), 0.25)
    
    def test_valid_directions(self):
        """Test that valid directions are accepted."""
        valid_directions = ['up', 'down', 'left', 'right']
        for direction in valid_directions:
            with self.subTest(direction=direction):
                self.assertIn(direction, self.walker.DIRECTION_KEYS)
    
    def test_invalid_direction(self):
        """Test that invalid direction raises ValueError."""
        with self.assertRaises(ValueError):
            self.walker.walk(direction='invalid')
    
    def test_is_position_walkable(self):
        """Test position walkability checking."""
        # Test bounds checking
        self.assertFalse(self.walker._is_position_walkable(-1, 0))  # Left of map
        self.assertFalse(self.walker._is_position_walkable(0, -1))  # Above map
        self.assertFalse(self.walker._is_position_walkable(
            self.walker._map_width, 0))  # Right of map
        self.assertFalse(self.walker._is_position_walkable(
            0, self.walker._map_height))  # Below map
        
        # Test walkable position (should be walkable by default)
        self.assertTrue(self.walker._is_position_walkable(0, 0))
        self.assertTrue(self.walker._is_position_walkable(
            self.walker._map_width // 2, self.walker._map_height // 2))
    
    def test_try_move(self):
        """Test movement attempt with collision detection."""
        # Test moving to a valid position
        initial_x, initial_y = self.walker._player_x, self.walker._player_y
        
        # Try moving right (should succeed if not blocked)
        result = self.walker._try_move('right')
        # Should succeed unless blocked by our test wall
        if self.walker._is_position_walkable(initial_x + 1, initial_y):
            self.assertTrue(result)
            self.assertEqual(self.walker._player_x, initial_x + 1)
            self.assertEqual(self.walker._player_y, initial_y)
        else:
            self.assertFalse(result)
            # Position should not have changed
            self.assertEqual(self.walker._player_x, initial_x)
            self.assertEqual(self.walker._player_y, initial_y)
    
    @patch('time.sleep')
    @patch('time.time')
    def test_walk_mocked(self, mock_time, mock_sleep):
        """Test walk method with mocked keyboard and time."""
        mock_keyboard = MagicMock()
        with patch.object(self.walker, 'keyboard', mock_keyboard):
            # Mock time to simulate 1 second passing
            mock_time.side_effect = [0, 0.5, 1.0]  # Start, middle, end
            
            # Mock _try_move to always return True (no collisions)
            with patch.object(self.walker, '_try_move', return_value=True):
                self.walker.walk(direction='up', duration=1.0)
                
                # Verify key press and release were called
                mock_keyboard.press.assert_called()
                mock_keyboard.release.assert_called()
    
    def test_stop(self):
        """Test stop method."""
        self.walker._is_walking = True
        self.walker.stop()
        self.assertFalse(self.walker._is_walking)
    
    def test_direction_keys_mapping(self):
        """Test that direction keys are correctly mapped."""
        self.assertEqual(self.walker.DIRECTION_KEYS['up'].name, 'up')
        self.assertEqual(self.walker.DIRECTION_KEYS['down'].name, 'down')
        self.assertEqual(self.walker.DIRECTION_KEYS['left'].name, 'left')
        self.assertEqual(self.walker.DIRECTION_KEYS['right'].name, 'right')


if __name__ == '__main__':
    unittest.main()