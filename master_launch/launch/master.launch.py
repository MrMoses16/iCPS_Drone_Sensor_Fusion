import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():

    # 1. Locate the share directories for all our packages
    airsim_bridge_dir = get_package_share_directory('airsim_drone_bridge')
    tf_broadcaster_dir = get_package_share_directory('drone_tf_broadcaster')
    stereo_vision_dir = get_package_share_directory('stereo_vision_pipeline')
    lidar_driver_dir = get_package_share_directory('lidar_driver')
    sensor_fusion_dir = get_package_share_directory('sensor_fusion_engine')
    flight_controller_dir = get_package_share_directory('flight_controller_bridge')

    # 2. Define the Launch Descriptions
    
    # Start the AirSim API Connection
    bridge_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(airsim_bridge_dir, 'launch', 'bridge.launch.py'))
    )

    # Establish the Physical Geometry of the Drone
    tf_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(tf_broadcaster_dir, 'launch', 'tf_tree.launch.py'))
    )

    # Start Stereo Pre-processing and Disparity mapping
    stereo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(stereo_vision_dir, 'launch', 'stereo_vision.launch.py'))
    )

    # Start LiDAR translation and filtering
    lidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(lidar_driver_dir, 'launch', 'lidar.launch.py'))
    )

    # Boot up OctoMap and the PointCloud Merger
    fusion_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(sensor_fusion_dir, 'launch', 'fusion.launch.py'))
    )

    # Start the XRCE-DDS agent and translate data for PX4
    px4_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(flight_controller_dir, 'launch', 'px4_bridge.launch.py'))
    )

    # 3. Return the execution list
    return LaunchDescription([
        bridge_launch,
        tf_launch,
        stereo_launch,
        lidar_launch,
        fusion_launch,
        px4_launch
    ])
