import launch
from launch_ros.actions import Node

def generate_launch_description():
    return launch.LaunchDescription([
        Node(
            package='airsim_drone_bridge',
            executable='state_publisher',
            name='airsim_state_publisher',
            output='screen',
            parameters=[
                {'update_rate_hz': 50.0}, # Fetch telemetry at 50Hz
                {'vehicle_name': 'MyDrone'}
            ]
        )
    ])
