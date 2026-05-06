import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    
    # Start the C++ Wrapper Node
    slam_node = Node(
        package='orb_slam3_ros2',
        executable='stereo_node',
        name='orb_slam3_stereo',
        output='screen'
    )

    return LaunchDescription([
        slam_node
    ])
