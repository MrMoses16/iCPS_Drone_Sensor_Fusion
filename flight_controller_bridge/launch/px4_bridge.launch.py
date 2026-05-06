import launch
from launch_ros.actions import Node
from launch.actions import ExecuteProcess

def generate_launch_description():
    # Automatically start the Micro XRCE-DDS Agent
    # UDP port 8888 is the default for PX4 SITL (Simulation)
    xrce_dds_agent = ExecuteProcess(
        cmd=['MicroXRCEAgent', 'udp4', '-p', '8888'],
        output='screen'
    )

    # Start the obstacle translator node
    translator_node = Node(
        package='flight_controller_bridge',
        executable='obstacle_translator',
        name='px4_obstacle_translator',
        output='screen'
    )

    return launch.LaunchDescription([
        xrce_dds_agent,
        translator_node
    ])
