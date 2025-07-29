import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.substitutions import TextSubstitution
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # node parameters file
    param_file = os.path.join(get_package_share_directory('robot4ws_teleop_keyboard'),
                            'config','params.yaml')

    # Launch arguments
    arg_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation time'
    )
    arg_python_venv_prefix = DeclareLaunchArgument(
        "env", default_value=TextSubstitution(text=(os.path.join(os.environ['HOME'],"p310Venv/bin/python3.10"))),
        description="Absolute path to the python environment to use"
    )
    arg_teleop_keyboard_ns = DeclareLaunchArgument(
        "ns_teleop", default_value=TextSubstitution(text="Archimede"),
        description="Namespace of the teleop_keyboard node"
    )

    #launch the node
    teleop_keyboard_node = Node(
        name='teleop_keyboard',
        package='robot4ws_teleop_keyboard',
        namespace=LaunchConfiguration('ns_teleop'),
        executable='teleop_keyboard',
        parameters=[param_file,
            {'use_sim_time': LaunchConfiguration('use_sim_time')}],
        prefix=[LaunchConfiguration('env')],
    )

    return LaunchDescription([
        arg_python_venv_prefix,
        arg_teleop_keyboard_ns,
        arg_use_sim_time,
        teleop_keyboard_node,
    ])
