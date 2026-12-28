from glob import glob

from setuptools import setup

name = "hippogripper_ros"
setup(
    name=name,
    version="0.1.0",
    packages=[name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + name]),
        ("share/" + name, ["package.xml"]),
        ("share/" + name + "/launch", glob("launch/*.py")),
        ("share/" + name + "/config", glob("config/*.yaml")),
    ],
    install_requires=["setuptools"],
    entry_points={"console_scripts": ["gripper_node = hippogripper_ros.gripper_node:main"]},
)
