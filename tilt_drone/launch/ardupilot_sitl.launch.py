#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Launch Arguments
    sitl_address = LaunchConfiguration('sitl_address')
    sitl_port_in = LaunchConfiguration('sitl_port_in')
    sitl_port_out = LaunchConfiguration('sitl_port_out')
    vehicle_type = LaunchConfiguration('vehicle_type')
    
    declare_sitl_address_cmd = DeclareLaunchArgument(
        'sitl_address',
        default_value='127.0.0.1',
        description='SITL address')
    
    declare_sitl_port_in_cmd = DeclareLaunchArgument(
        'sitl_port_in', 
        default_value='9002',
        description='SITL input port')
    
    declare_sitl_port_out_cmd = DeclareLaunchArgument(
        'sitl_port_out',
        default_value='9003', 
        description='SITL output port')
    
    declare_vehicle_type_cmd = DeclareLaunchArgument(
        'vehicle_type',
        default_value='quadplane',
        description='Vehicle type for ArduPilot')

    # Start ArduPilot SITL
    start_ardupilot_cmd = ExecuteProcess(
        cmd=[
            'sim_vehicle.py',
            '--vehicle', vehicle_type,
            '--aircraft', 'tilt_drone',
            '--map',
            '--console',
            '--out', '127.0.0.1:14550',
            '--out', '127.0.0.1:14551',
            '--sitl', f'{sitl_address}:{sitl_port_in}',
            '--speedup', '1'
        ],
        output='screen',
        shell=True
    )

    # MAVROS Node for MAVLink communication
    mavros_cmd = Node(
        package='mavros',
        executable='mavros_node',
        name='mavros',
        output='screen',
        parameters=[{
            'fcu_url': 'udp://:14550@127.0.0.1:14551',
            'gcs_url': '',
            'target_system_id': 1,
            'target_component_id': 1,
            'fcu_protocol': 'v2.0',
            'system_id': 255,
            'component_id': 240
        }],
        remappings=[
            ('/mavros/imu/data', '/tilt_drone/imu'),
            ('/mavros/global_position/global', '/tilt_drone/gps/fix'),
            ('/mavros/altitude', '/tilt_drone/air_pressure')
        ]
    )

    # Create launch description
    ld = LaunchDescription()

    # Add launch arguments
    ld.add_action(declare_sitl_address_cmd)
    ld.add_action(declare_sitl_port_in_cmd)
    ld.add_action(declare_sitl_port_out_cmd)
    ld.add_action(declare_vehicle_type_cmd)

    # Add processes
    ld.add_action(start_ardupilot_cmd)
    ld.add_action(mavros_cmd)

    return ld