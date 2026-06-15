from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.actions import TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():
    gazebo_ros_dir = get_package_share_directory('gazebo_ros')
    turtlebot3_gazebo_dir = get_package_share_directory('turtlebot3_gazebo')

    gzserver_launch = os.path.join(
        gazebo_ros_dir,
        'launch',
        'gzserver.launch.py'
    )

    gzclient_launch = os.path.join(
        gazebo_ros_dir,
        'launch',
        'gzclient.launch.py'
    )

    world = os.path.join(
        turtlebot3_gazebo_dir,
        'worlds',
        'turtlebot3_world.world'
    )

    model_file = os.path.join(
        turtlebot3_gazebo_dir,
        'models',
        'turtlebot3_burger',
        'model.sdf'
    )

    urdf_file = os.path.join(
        turtlebot3_gazebo_dir,
        'urdf',
        'turtlebot3_burger.urdf'
    )

    with open(urdf_file, 'r') as infp:
        robot_description = infp.read()

    use_sim_time = LaunchConfiguration('use_sim_time')
    x_pose = LaunchConfiguration('x_pose')
    y_pose = LaunchConfiguration('y_pose')

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use Gazebo simulation clock'
        ),

        DeclareLaunchArgument(
            'x_pose',
            default_value='-2.0',
            description='Initial x position'
        ),

        DeclareLaunchArgument(
            'y_pose',
            default_value='-0.5',
            description='Initial y position'
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gzserver_launch),
            launch_arguments={
                'world': world,
                'verbose': 'true',
                'factory': 'true',
                'init': 'true',
                'force_system': 'true'
            }.items()
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gzclient_launch)
        ),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'robot_description': robot_description
            }]
        ),

        TimerAction(
            period=20.0,
            actions=[
                Node(
                    package='gazebo_ros',
                    executable='spawn_entity.py',
                    arguments=[
                        '-entity', 'burger',
                        '-file', model_file,
                        '-x', x_pose,
                        '-y', y_pose,
                        '-z', '0.01',
                        '-timeout', '120.0'
                    ],
                    output='screen'
                )
            ]
        ),

    ])
