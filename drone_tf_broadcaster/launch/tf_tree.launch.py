import launch
from launch_ros.actions import Node

def generate_launch_description():
    
    # 1. Start the Dynamic Broadcaster (odom -> base_link)
    dynamic_tf = Node(
        package='drone_tf_broadcaster',
        executable='dynamic_tf_node',
        name='dynamic_tf_node',
        output='screen'
    )

    # 2. Static Transform: base_link -> lidar_link
    # Example: Placed exactly on the center of the drone, but 10cm up (Z = 0.1)
    lidar_static_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='lidar_static_tf',
        arguments=['0', '0', '0.1', '0', '0', '0', 'base_link', 'lidar_link']
    )

    # 3. Static Transform: base_link -> left_camera
    # Example: Placed 10cm forward (X), 5cm left (Y), 0cm up (Z)
    left_camera_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='left_camera_tf',
        arguments=['0.10', '0.05', '0', '0', '0', '0', 'base_link', 'left_camera']
    )

    # 4. Static Transform: base_link -> right_camera
    # Example: Placed 10cm forward (X), 5cm right (Y), 0cm up (Z)
    right_camera_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='right_camera_tf',
        arguments=['0.10', '-0.05', '0', '0', '0', '0', 'base_link', 'right_camera']
    )

    return launch.LaunchDescription([
        dynamic_tf,
        lidar_static_tf,
        left_camera_tf,
        right_camera_tf
    ])
