import launch
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.actions import Node

def generate_launch_description():
    
    # Declare an argument to switch modes (Defaults to simulation mode)
    mode_arg = DeclareLaunchArgument(
        'field_mode',
        default_value='False',
        description='Set to True to evaluate against LiDAR, False to evaluate against AirSim Ground Truth'
    )

    # 1. The Simulation Evaluator (Runs only if field_mode is False)
    sim_eval_node = Node(
        package='depth_evaluator',
        executable='sim_evaluator',
        name='sim_evaluator_node',
        output='screen',
        condition=IfCondition(launch.substitutions.PythonExpression(["not ", LaunchConfiguration('field_mode')]))
    )

    # 2. The Field Evaluator (Runs only if field_mode is True)
    field_eval_node = Node(
        package='depth_evaluator',
        executable='field_evaluator',
        name='field_evaluator_node',
        output='screen',
        condition=IfCondition(LaunchConfiguration('field_mode'))
    )

    return launch.LaunchDescription([
        mode_arg,
        sim_eval_node,
        field_eval_node
    ])
