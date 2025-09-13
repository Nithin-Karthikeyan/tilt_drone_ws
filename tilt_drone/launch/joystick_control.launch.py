#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Package directory
    pkg_tilt_drone = get_package_share_directory('vihang_description')
    
    # Config file path
    joy_config = os.path.join(pkg_tilt_drone, 'config', 'joystick_config.yaml')
    
    # Launch Arguments
    joy_dev = LaunchConfiguration('joy_dev')
    joy_config_file = LaunchConfiguration('joy_config')
    
    declare_joy_dev_cmd = DeclareLaunchArgument(
        'joy_dev',
        default_value='/dev/input/js0',
        description='Joystick device')
    
    declare_joy_config_cmd = DeclareLaunchArgument(
        'joy_config',
        default_value=joy_config,
        description='Joystick configuration file')

    # Joy Node
    joy_node = Node(
        package='joy',
        executable='joy_node',
        name='joy_node',
        parameters=[{
            'dev': joy_dev,
            'deadzone': 0.05,
            'autorepeat_rate': 20.0
        }]
    )

    # Teleop Node
    teleop_node = Node(
        package='tilt_drone_description',  # You'll create this node
        executable='tilt_drone_teleop',
        name='tilt_drone_teleop',
        output='screen',
        parameters=[joy_config_file],
        remappings=[
            ('joy', 'joy'),
            ('cmd_vel', '/tilt_drone/cmd_vel'),
            ('tilt_cmd', '/tilt_drone/tilt_cmd')
        ]
    )

    # Create launch description
    ld = LaunchDescription()

    # Add arguments
    ld.add_action(declare_joy_dev_cmd)
    ld.add_action(declare_joy_config_cmd)

    # Add nodes
    ld.add_action(joy_node)
    ld.add_action(teleop_node)

    return ld