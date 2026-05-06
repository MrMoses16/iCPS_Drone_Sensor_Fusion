import launch
from launch_ros.actions import Node

def generate_launch_description():
    # 1. Custom Python Node to merge LiDAR and Stereo clouds
    merger_node = Node(
        package='sensor_fusion_engine',
        executable='pointcloud_merger',
        name='pointcloud_merger_node',
        output='screen'
    )

    # 2. The core OctoMap Server
    octomap_node = Node(
        package='octomap_server',
        executable='octomap_server_node',
        name='octomap_server',
        output='screen',
        parameters=[
            {'resolution': 0.1},          # 10cm voxels (perfect for forest branches)
            {'frame_id': 'odom'},         # The global map frame
            {'base_frame_id': 'base_link'}, # The drone's frame
            {'sensor_model/max_range': 10.0}, # Ignore data further than 10m
            {'latch': False}
        ],
        remappings=[
            # Tell OctoMap to listen to our custom merged topic
            ('cloud_in', '/sensor_fusion/merged_pointcloud') 
        ]
    )

    return launch.LaunchDescription([
        merger_node,
        octomap_node
    ])
