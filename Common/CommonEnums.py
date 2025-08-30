'''
Includes some common enums that can be reused across the subsystems.

Common Enums is leveraged by the Lazy Susan to associate strings and enums
for bin configuration
'''

from enum import Enum

# Enum for representing the colours
# to get the string equivalent: use str(Colour.green)
class Colour(Enum):
    green  = 1
    yellow = 2
    red    = 3
    orange = 4
    blue   = 5
    purple = 6
    misc   = 7