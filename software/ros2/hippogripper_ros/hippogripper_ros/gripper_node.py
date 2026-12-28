"""GripperCommand action server.

goal.command.position    gap between the gripping faces, metres
goal.command.max_effort  force per finger, newtons (0 = default_force)
"""
import threading

import rclpy
from control_msgs.action import GripperCommand
from rclpy.action import ActionServer
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_srvs.srv import Trigger

from hippogripper import BusError, FeetechBus, Gripper, GripperConfig, GripperError
from hippogripper import geometry as geo


class GripperNode(Node):
    def __init__(self):
        super().__init__("sts_gripper")
        calibration = self.declare_parameter("calibration_file", "").value
        port = self.declare_parameter("port", "").value
        self.default_force = self.declare_parameter("default_force", 15.0).value
        config = GripperConfig.load(calibration) if calibration else GripperConfig()
        if not calibration:
            self.get_logger().warn("no calibration_file: run `hippogripper calibrate` first")
        if port:
            config.port = port
        self.gripper = Gripper(FeetechBus(config.port), config)
        self.gripper.connect()
        self.lock = threading.Lock()
        group = ReentrantCallbackGroup()
        self.joints = self.create_publisher(JointState, "joint_states", 10)
        self.create_timer(0.05, self.publish_state, callback_group=group)
        self.create_service(Trigger, "~/release", self.release, callback_group=group)
        self.server = ActionServer(self, GripperCommand, "~/gripper_cmd", self.execute,
                                   callback_group=group)

    def publish_state(self):
        if not self.lock.acquire(blocking=False):
            return
        try:
            width = self.gripper.width() / 1000.0
        except BusError as exc:
            self.get_logger().warn(str(exc), throttle_duration_sec=2.0)
            return
        finally:
            self.lock.release()
        message = JointState()
        message.header.stamp = self.get_clock().now().to_msg()
        message.name = ["gripper_left_finger_joint", "gripper_right_finger_joint"]
        message.position = [width / 2.0, width / 2.0]
        self.joints.publish(message)

    def execute(self, goal_handle):
        command = goal_handle.request.command
        width_mm = command.position * 1000.0
        force = command.max_effort if command.max_effort > 0 else self.default_force
        result = GripperCommand.Result()
        try:
            with self.lock:
                g = self.gripper
                target = geo.angle_from_width(width_mm, g.fingers)
                closing = width_mm < g.width()
                used = g.command_angle(target, geo.torque_fraction_for_force(force, target)
                                       if closing else 1.0)
                arrived = g.wait(target)
                angle = sum(g.angles()) / 2.0
                result.position = geo.width_from_angle(angle, g.fingers) / 1000.0
                result.effort = geo.force_for_torque_fraction(used, angle)
                result.reached_goal = arrived
                result.stalled = not arrived
        except (GripperError, BusError) as exc:
            self.get_logger().error(str(exc))
            goal_handle.abort()
            return result
        goal_handle.succeed()
        return result

    def release(self, request, response):
        with self.lock:
            self.gripper.off()
        response.success, response.message = True, "torque off"
        return response


def main():
    rclpy.init()
    node = GripperNode()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
