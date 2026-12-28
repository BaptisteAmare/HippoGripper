import math

import pytest

from hippogripper import FeetechBus, Gripper, GripperConfig, GripperError
from hippogripper import geometry as geo
from hippogripper import registers as reg
from hippogripper.bus import packet
from hippogripper.sim import SimPort


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t

    def sleep(self, seconds):
        self.t += seconds


def make(**sim):
    port = SimPort(**sim)
    clock = Clock()
    config = GripperConfig(fingers=port.fingers.name, direction=port.direction)
    return Gripper(FeetechBus(serial_port=port), config, sleep=clock.sleep, clock=clock), port


def test_packet_matches_the_protocol():
    # ping of servo 1, from the Feetech protocol manual
    assert packet(1, 1) == bytes.fromhex("ffff010201fb")


def test_width_model():
    wide = geo.FINGERS["wide"]
    assert geo.width_from_angle(-36.5, wide) == pytest.approx(0.04, abs=0.05)
    assert geo.width_from_angle(36.5, wide) == pytest.approx(99.96, abs=0.05)
    for width in (5, 30, 80):
        assert geo.width_from_angle(geo.angle_from_width(width, wide), wide) == pytest.approx(width)


def test_tool_length_matches_the_build_guide():
    assert geo.tool_length(36.5, geo.FINGERS["wide"]) == pytest.approx(154, abs=0.5)
    assert geo.tool_length(0, geo.FINGERS["wide"]) == pytest.approx(162)
    assert geo.tool_length(36.5, geo.FINGERS["slim"]) == pytest.approx(181, abs=0.5)
    assert geo.tool_length(0, geo.FINGERS["slim"], camera=True) == pytest.approx(199.5)


@pytest.mark.parametrize("direction", [1, -1])
def test_open_and_move(direction):
    g, _ = make(direction=direction)
    g.connect()
    assert g.open()
    assert g.width() > 95
    assert g.move_to_width(40)
    assert g.width() == pytest.approx(40, abs=2.5)


def test_arms_move_in_opposite_directions():
    g, port = make()
    g.connect()
    g.open()
    left, right = (port.servos[i].position for i in (1, 2))
    assert left - reg.CENTER == pytest.approx(reg.CENTER - right, abs=1)
    assert left > reg.CENTER


def test_grasp_detects_a_part_and_limits_torque():
    g, port = make(object_width=40.0, start_angle=20.0)
    g.connect()
    result = g.grasp(force_n=15, expected_width_mm=40)
    assert result.object_detected
    assert result.width_mm == pytest.approx(40, abs=2)
    expected = geo.torque_fraction_for_force(15, geo.angle_from_width(40, g.fingers))
    assert result.torque_fraction == pytest.approx(expected, abs=0.001)
    assert port.servos[1].get16(reg.TORQUE_LIMIT) == round(expected * 1000)


def test_grasp_on_nothing():
    g, _ = make(start_angle=20.0)
    g.connect()
    assert not g.grasp().object_detected


def test_torque_is_capped():
    g, port = make()
    g.connect()
    g.grasp(force_n=500)
    assert port.servos[1].get16(reg.TORQUE_LIMIT) == 350
    assert port.servos[2].get16(reg.TORQUE_LIMIT) == 350


def test_enable_does_not_jump():
    g, port = make(start_angle=12.0)
    g.connect()
    g.enable()
    for i in (1, 2):
        assert port.servos[i].get16(reg.GOAL_POSITION) == port.servos[i].get16(reg.PRESENT_POSITION)


def test_disagreeing_arms_stop_everything():
    g, port = make()
    port.servos[1].position = reg.CENTER + 150
    port.servos[1].set16(reg.PRESENT_POSITION, reg.CENTER + 150)
    with pytest.raises(GripperError):
        g.connect()
    assert port.servos[1].mem[reg.TORQUE_ENABLE] == 0


def test_missing_servo():
    g, port = make()
    del port.servos[2]
    with pytest.raises(GripperError):
        g.connect()


def test_config_round_trip(tmp_path):
    path = tmp_path / "g.json"
    GripperConfig(zero_left=2100, fingers="slim", camera=True).save(path)
    assert GripperConfig.load(path).zero_left == 2100
