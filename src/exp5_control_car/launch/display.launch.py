from launch import LaunchDescription

from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory

import os

import xacro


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

    return LaunchDescription([

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[
                {'robot_description': robot_desc}
            ]
        ),

        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui'
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            output='screen'
        )

    ])