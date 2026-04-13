import math

def distance(p1, p2):
    """Euclidean distance between two points (with x,y attributes)."""
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

def lerp(start, end, t):
    """Linear interpolation clamped between 0 and 1."""
    t = max(0.0, min(1.0, t))
    return start + (end - start) * t

def clamp(value, min_val, max_val):
    return max(min_val, min(max_val, value))

def map_range(value, in_min, in_max, out_min, out_max):
    """Map a value from one range to another."""
    return (value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

def smooth_damp(current, target, current_velocity, smooth_time, max_speed, delta_time):
    """Smoothly interpolate toward target (like Unity's SmoothDamp)."""
    smooth_time = max(0.0001, smooth_time)
    omega = 2.0 / smooth_time
    x = omega * delta_time
    exp = 1.0 / (1.0 + x + 0.48 * x * x + 0.235 * x * x * x)
    change = current - target
    temp = (current_velocity + omega * change) * delta_time
    new_velocity = (current_velocity - omega * temp) * exp
    new_value = target + (change + temp) * exp
    if (target - current > 0.0) == (new_value > target):
        new_value = target
        new_velocity = 0.0
    return new_value, new_velocity