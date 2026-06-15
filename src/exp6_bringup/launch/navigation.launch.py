from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():
    nav2_launch = os.path.join(
        get_package_share_directory('nav2_bringup'),
        'launch',
        'bringup_launch.py'
    )

    default_map = os.path.expanduser('~/map.yaml')

    params_file = os.path.join(
        get_package_share_directory('turtlebot3_navigation2'),
        'param',
        'humble',
        'burger.yaml'
    )

    rviz_config = os.path.join(
        get_package_share_directory('exp6_bringup'),
        'rviz',
        'exp6_navigation.rviz'
    )

    use_sim_time = LaunchConfiguration('use_sim_time')
    map_file = LaunchConfiguration('map')

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use Gazebo simulation clock'
        ),

        DeclareLaunchArgument(
            'map',
            default_value=default_map,
            description='Full path to the saved map yaml file'
        ),

        DeclareLaunchArgument(
            'params_file',
            default_value=params_file,
            description='Full path to Nav2 parameters file'
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(nav2_launch),
            launch_arguments={
                'map': map_file,
                'use_sim_time': use_sim_time,
                'params_file': LaunchConfiguration('params_file')
            }.items()
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config],
            parameters=[{'use_sim_time': use_sim_time}],
            output='screen'
        ),
    ])
