import launch
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode

def generate_launch_description():
    # Standard CPU-based Stereo Disparity Node
    disparity_node = ComposableNode(
        package='stereo_image_proc',
        plugin='stereo_image_proc::DisparityNode',
        name='disparity_node',
        parameters=[{
            'approximate_sync': True, # Crucial for simulated/webcam environments
            'queue_size': 10,
            'correlation_window_size': 15,
            'min_disparity': 0,
            'disparity_range': 64,
        }],
        remappings=[
            ('left/image_rect', '/airsim/left/image'),
            ('left/camera_info', '/airsim/left/camera_info'),
            ('right/image_rect', '/airsim/right/image'),
            ('right/camera_info', '/airsim/right/camera_info'),
            # Ensure the output pointcloud topic matches what our merger expects
            ('points2', '/stereo_vision_pipeline/pointcloud') 
        ]
    )

    # Standard PointCloud generator (takes the disparity and creates the 3D cloud)
    pointcloud_node = ComposableNode(
        package='stereo_image_proc',
        plugin='stereo_image_proc::PointCloudNode',
        name='pointcloud_node',
        parameters=[{
            'approximate_sync': True,
            'queue_size': 10,
        }],
        remappings=[
            ('left/image_rect_color', '/airsim/left/image'),
            ('left/camera_info', '/airsim/left/camera_info'),
            ('right/camera_info', '/airsim/right/camera_info'),
            ('points2', '/stereo_vision_pipeline/pointcloud')
        ]
    )

    container = ComposableNodeContainer(
        name='stereo_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[disparity_node, pointcloud_node],
        output='screen'
    )

    return launch.LaunchDescription([container])
