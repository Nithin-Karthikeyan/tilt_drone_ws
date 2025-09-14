#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node


def generate_launch_description():
    # Package Directory - UPDATED for your package name
    pkg_tilt_drone = get_package_share_directory('tilt_drone')
    
    # Paths - UPDATED for your package structure
    urdf_file = os.path.join(pkg_tilt_drone, 'urdf', 'tilt_drone.urdf.xacro')
    controller_config_file = os.path.join(pkg_tilt_drone, 'config', 'controllers.yaml')
    
    # World file paths - check both locations
    custom_world_file = os.path.join(pkg_tilt_drone, 'worlds', 'empty.sdf')
    default_world_file = 'empty.sdf'  # Gazebo's built-in empty world
    
    # Check if custom world exists, otherwise use default
    if os.path.exists(custom_world_file):
        world_file = custom_world_file
    else:
        world_file = default_world_file
    
    # Launch Arguments
    use_sim_time = LaunchConfiguration('use_sim_time')
    world = LaunchConfiguration('world')
    gui = LaunchConfiguration('gui')
    headless = LaunchConfiguration('headless')
    
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true')
    
    declare_world_cmd = DeclareLaunchArgument(
        'world',
        default_value=world_file,
        description='Full path to world model file to load')
    
    declare_gui_cmd = DeclareLaunchArgument(
        'gui',
        default_value='true',
        description='Set to "false" to run headless.')
    
    declare_headless_cmd = DeclareLaunchArgument(
        'headless',
        default_value='false',
        description='Set to "true" to run headless.')

    # Start Gazebo Harmonic
    start_gazebo_cmd = ExecuteProcess(
        cmd=['gz', 'sim', world, '-v', '3'],
        output='screen',
        condition=IfCondition(gui)
    )
    
    # Start Gazebo Harmonic headless
    start_gazebo_headless_cmd = ExecuteProcess(
        cmd=['gz', 'sim', world, '--headless-rendering', '-v', '3'],
        output='screen',
        condition=IfCondition(headless)
    )

    # Robot State Publisher
    robot_state_publisher_cmd = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'robot_description': Command(['xacro ', urdf_file])
        }]
    )

    # Controller Manager
    controller_manager_cmd = Node(
        package='controller_manager',
        executable='ros2_control_node',
        name='controller_manager',
        output='screen',
        parameters=[
            {'use_sim_time': use_sim_time},
            controller_config_file
        ]
    )

    # Joint State Broadcaster (reads joint states)
    joint_state_broadcaster_cmd = Node(
        package='controller_manager',
        executable='spawner',
        name='joint_state_broadcaster_spawner',
        arguments=['joint_state_broadcaster'],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )

    # Position Controller (writes joint commands)
    position_controller_cmd = Node(
        package='controller_manager',
        executable='spawner',
        name='position_controller_spawner',
        arguments=['tilt_position_controller'],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )
    # Velocity Controller for propellers  
    velocity_controller_cmd = Node(
        package='controller_manager',
        executable='spawner',
        name='velocity_controller_spawner',
        arguments=['prop_velocity_controller'],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )

    # ros_gz bridge for essential topics + joint states
    bridge_cmd = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='ros_gz_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            '/tf_static@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
        ],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )

    # Spawn Robot using ros_gz_sim
    spawn_robot_cmd = Node(
        package='ros_gz_sim',
        executable='create',
        name='spawn_tilt_drone',
        arguments=[
            '-entity', 'tilt_drone',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0', 
            '-z', '0.5'
        ],
        output='screen'
    )

    # Create launch description
    ld = LaunchDescription()

    # Add launch arguments
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_world_cmd)
    ld.add_action(declare_gui_cmd)
    ld.add_action(declare_headless_cmd)

    # Add nodes in order
    ld.add_action(start_gazebo_cmd)
    ld.add_action(start_gazebo_headless_cmd)
    ld.add_action(robot_state_publisher_cmd)
    ld.add_action(bridge_cmd)
    
    # Delay spawning robot to ensure Gazebo is fully loaded
    ld.add_action(TimerAction(
        period=10.0,
        actions=[spawn_robot_cmd]
    ))
    
    # Start controller manager after robot spawn
    ld.add_action(TimerAction(
        period=15.0,
        actions=[controller_manager_cmd]
    ))
    
    # Start controllers after controller manager
    ld.add_action(TimerAction(
        period=20.0,
        actions=[joint_state_broadcaster_cmd]
    ))
    
    ld.add_action(TimerAction(
        period=25.0,
        actions=[position_controller_cmd]
    ))
    
    ld.add_action(TimerAction(
        period=30.0,
        actions=[velocity_controller_cmd]
    ))

    return ld