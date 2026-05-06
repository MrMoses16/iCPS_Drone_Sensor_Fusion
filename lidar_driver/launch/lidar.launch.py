import launch
from launch_ros.actions import Node

def generate_launch_description():
    return launch.LaunchDescription([
        Node(
            package='lidar_driver',
            executable='lidar_processor',
            name='lidar_processor_node',
            output='screen',
            parameters=[
                {'min_distance_filter': 0.5},
                {'max_distance_filter': 20.0}
            ]
        )
    ])
