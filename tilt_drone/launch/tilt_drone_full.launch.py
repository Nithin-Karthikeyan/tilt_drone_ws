#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    # Package directory
    pkg_tilt_drone = get_package_share_directory('vihang_description')
    
    # Launch Arguments
    use_joystick = LaunchConfiguration('use_joystick')
    use_ardupilot = LaunchConfiguration('use_ardupilot')
    gui = LaunchConfiguration('gui')
    
    declare_use_joystick_cmd = DeclareLaunchArgument(
        'use_joystick',
        default_value='true',
        description='Enable joystick control')
    
    declare_use_ardupilot_cmd = DeclareLaunchArgument(
        'use_ardupilot',
        default_value='true',
        description='Enable ArduPilot SITL')
    
    declare_gui_cmd = DeclareLaunchArgument(
        'gui',
        default_value='true',
        description='Enable Gazebo GUI')

    # 1. Launch Gazebo with drone
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            pkg_tilt_drone, '/launch/spawn_tilt_drone.launch.py'
        ]),
        launch_arguments={
            'gui': gui
        }.items()
    )

    # 2. Launch ArduPilot SITL (delayed to let Gazebo start)
    ardupilot_launch = TimerAction(
        period=5.0,  # Wait 5 seconds for Gazebo to fully start
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource([
                    pkg_tilt_drone, '/launch/ardupilot_sitl.launch.py'
                ])
            )
        ]
    )

    # 3. Launch Joystick Control (delayed further)
    joystick_launch = TimerAction(
        period=10.0,  # Wait 10 seconds for ArduPilot to initialize
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource([
                    pkg_tilt_drone, '/launch/joystick_control.launch.py'
                ])
            )
        ]
    )

    # Create launch description
    ld = LaunchDescription()

    # Add arguments
    ld.add_action(declare_use_joystick_cmd)
    ld.add_action(declare_use_ardupilot_cmd)
    ld.add_action(declare_gui_cmd)

    # Add launches in sequence
    ld.add_action(gazebo_launch)
    ld.add_action(ardupilot_launch)
    ld.add_action(joystick_launch)

    return ld