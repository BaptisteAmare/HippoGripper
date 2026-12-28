"""Gripper kinematics. Angles are arm angles: 0 = arms vertical, positive = open.

Distances come from the CAD model: pivots 70 mm apart, arms 42 mm long,
parallelogram linkage, so the fingers stay parallel.
"""
import math
from dataclasses import dataclass

HALF_PIVOT_SPACING = 35.0   # mm
ARM_LENGTH = 42.0           # mm
PIVOT_HEIGHT = 57.0         # mm above the gripper's robot face
CAMERA_PLATE = 10.5         # mm added under the gripper by the camera flange adapter
STALL_TORQUE = 2.9          # Nm, STS3215 12 V
ANGLE_LIMIT = 36.5          # deg, mechanical range


@dataclass(frozen=True)
class FingerSet:
    name: str
    face_offset: float      # mm from the finger's pivot plane to its gripping face
    length: float           # mm above the upper pivot
    max_payload_kg: float   # advised, not certified


FINGERS = {
    "wide": FingerSet("wide", 10.0, 63.0, 1.0),
    "slim75": FingerSet("slim75", 10.5, 75.0, 0.3),
    "slim": FingerSet("slim", 10.5, 90.0, 0.3),
    "slim100": FingerSet("slim100", 10.5, 100.0, 0.2),
}


def width_from_angle(angle_deg, fingers):
    """Gap between the two gripping faces, mm (never below 0)."""
    half = HALF_PIVOT_SPACING + ARM_LENGTH * math.sin(math.radians(angle_deg)) - fingers.face_offset
    return max(0.0, 2.0 * half)


def angle_from_width(width_mm, fingers):
    s = (width_mm / 2.0 + fingers.face_offset - HALF_PIVOT_SPACING) / ARM_LENGTH
    angle = math.degrees(math.asin(max(-1.0, min(1.0, s))))
    return max(-ANGLE_LIMIT, min(ANGLE_LIMIT, angle))


def tool_length(angle_deg, fingers, camera=False):
    """Distance from the robot flange to the finger tips, mm."""
    z = PIVOT_HEIGHT + ARM_LENGTH * math.cos(math.radians(angle_deg)) + fingers.length
    return z + (CAMERA_PLATE if camera else 0.0)


def torque_fraction_for_force(force_n, angle_deg):
    """Servo torque limit (0..1) giving about force_n per finger. Friction ignored."""
    return force_n * (ARM_LENGTH / 1000.0) * math.cos(math.radians(angle_deg)) / STALL_TORQUE


def force_for_torque_fraction(fraction, angle_deg):
    return fraction * STALL_TORQUE / (ARM_LENGTH / 1000.0 * math.cos(math.radians(angle_deg)))
