#!/usr/bin/env python
import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the game
import freegames.cannon
freegames.cannon.main()
