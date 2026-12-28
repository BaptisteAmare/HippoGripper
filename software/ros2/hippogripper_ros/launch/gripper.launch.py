from launch import LaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    params = PathJoinSubstitution([FindPackageShare("hippogripper_ros"), "config", "gripper.yaml"])
    return LaunchDescription([
        Node(package="hippogripper_ros", executable="gripper_node", name="sts_gripper",
             parameters=[params], output="screen"),
    ])
