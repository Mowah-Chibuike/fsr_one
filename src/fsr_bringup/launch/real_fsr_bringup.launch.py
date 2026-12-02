import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    localization_pkg_share = get_package_share_directory('fsr_localization')
    localization_pkg_dir = os.path.join(localization_pkg_share, 'launch')

    controllers_pkg_share = get_package_share_directory('fsr_controllers')
    controllers_pkg_dir = os.path.join(controllers_pkg_share, 'launch')

    imu_node = Node(
        package="fsr_utils",
        executable="mpu6050_driver.py"
    )

    def include(dir, filename):
        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(dir, filename)),
            launch_arguments={'use_sim_time': 'false'}.items(),
        )

    hardware_interface = include(controllers_pkg_dir, 'hardware_interface.launch.py')
    local_localization = include(localization_pkg_dir, 'local_localization.launch.py')
    global_localization = include(localization_pkg_dir, 'global_localization.launch.py')
    teleop_mux = include(controllers_pkg_dir, 'twist_mux_control.launch.py')

    return LaunchDescription([
        imu_node,
        hardware_interface,
        TimerAction(period=5.0, actions=[local_localization]),
        TimerAction(period=8.0, actions=[global_localization]),
        teleop_mux,
    ])