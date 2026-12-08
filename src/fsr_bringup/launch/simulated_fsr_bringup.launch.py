import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    bringup_pkg_share = get_package_share_directory('fsr_bringup')
    bringup_pkg_dir = os.path.join(bringup_pkg_share, 'launch')

    display_pkg_share = get_package_share_directory('fsr_description')
    display_pkg_dir = os.path.join(display_pkg_share, 'launch')

    localization_pkg_share = get_package_share_directory('fsr_localization')
    localization_pkg_dir = os.path.join(localization_pkg_share, 'launch')

    controllers_pkg_share = get_package_share_directory('fsr_controllers')
    controllers_pkg_dir = os.path.join(controllers_pkg_share, 'launch')

    use_sim_time = LaunchConfiguration('use_sim_time')

    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation clock',
    )

    def include(dir, filename, args=None):

        if args is None:
            args={'use_sim_time': use_sim_time}
        else:
            args['use_sim_time'] = use_sim_time

        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(dir, filename)),
            launch_arguments=args.items(),
        )

    gazebo = include(display_pkg_dir, 'gazebo.launch.py', {'world_name': 'no_roof_small_warehouse'})
    local_localization = include(localization_pkg_dir, 'local_localization.launch.py')
    global_localization = include(localization_pkg_dir, 'global_localization.launch.py')
    teleop_mux = include(controllers_pkg_dir, 'twist_mux_control.launch.py')

    return LaunchDescription([
        declare_use_sim_time,
        gazebo,
        TimerAction(period=5.0, actions=[local_localization]),
        TimerAction(period=8.0, actions=[global_localization]),
        teleop_mux,
    ])