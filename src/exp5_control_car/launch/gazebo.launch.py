from launch import LaunchDescription

from launch.actions import ExecuteProcess

from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory

import xacro
import os


def generate_launch_description():

    pkg_path = get_package_share_directory(
        'exp5_control_car'
    )

    xacro_file = os.path.join(
        pkg_path,
        'urdf',
        'car.urdf.xacro'
    )

    robot_desc = xacro.process_file(
        xacro_file
    ).toxml()

    world_file = os.path.join(
        pkg_path,
        'worlds',
        'exp5_world.world'
    )

    return LaunchDescription([

        ExecuteProcess(
            cmd=[
                'gazebo',
                '--verbose',
                world_file,
                '-s',
                'libgazebo_ros_factory.so'
            ],
            output='screen'
        ),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[
                {'robot_description': robot_desc}
            ]
        ),

        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-entity',
                'exp5_car',
                '-topic',
                'robot_description'
            ],
            output='screen'
        )

    ])