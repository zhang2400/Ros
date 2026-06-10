from launch import LaunchDescription

from launch_ros.actions import Node


def generate_launch_description():

    return LaunchDescription([

        Node(
            package='exp5_control_car',
            executable='exp5_control',
            output='screen'
        )

    ])