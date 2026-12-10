    import os
    from launch import LaunchDescription
    from launch.actions import DeclareLaunchArgument, LogInfo, RegisterEventHandler
    from launch.event_handlers import OnProcessStart
    from launch.substitutions import LaunchConfiguration
    from launch_ros.actions import Node
    from ament_index_python.packages import get_package_share_directory


    def generate_launch_description():

        slam_arg_directory = get_package_share_directory("fsr_mapping")
        lifecycle_nodes = ["map_saver_server"]

        use_sim_time_arg = DeclareLaunchArgument(
            "use_sim_time",
            default_value="true"
        )

        slam_config_arg = DeclareLaunchArgument(
            "slam_config",
            default_value=os.path.join(slam_arg_directory, "config", "slam_toolbox.yaml")
        )

        use_sim_time = LaunchConfiguration("use_sim_time")
        slam_config = LaunchConfiguration("slam_config")

        slam_toolbox = Node(
            package="slam_toolbox",
            executable="sync_slam_toolbox_node",
            name="slam_toolbox",
            output="screen",
            parameters=[
                slam_config,
                {"use_sim_time": use_sim_time}
            ]
        )

        log_after_slam_start = RegisterEventHandler(
            OnProcessStart(
                target_action=slam_toolbox,
                on_start=[
                    LogInfo(msg='[Launch] slam_toolbox has successfully started!')
                ],
            )
        )

        nav2_map_saver = Node(
            package="nav2_map_server",
            executable="map_saver_server",
            name="map_saver_server",
            output="screen",
            parameters=[
                {"save_map_timeout": 5.0},
                {"use_sim_time": use_sim_time},
                {"free_thresh_default": 0.196},
                {"occupied_thresh_default": 0.65}
            ]
        )

        log_after_map_saver_start = RegisterEventHandler(
            OnProcessStart(
                target_action=nav2_map_saver,
                on_start=[
                    LogInfo(msg='[Launch] nav2_map_saver has successfully started!')
                ],
            )
        )

        nav2_lifecycle_manager = Node(
            package="nav2_lifecycle_manager",
            executable="lifecycle_manager",
            name="lifecycle_manager",
            output="screen",
            parameters=[
                {"node_names": lifecycle_nodes},
                {"use_sim_time:": use_sim_time}
            ]
        )

        log_after_lifecycle_manager_start = RegisterEventHandler(
            OnProcessStart(
                target_action=nav2_lifecycle_manager,
                on_start=[
                    LogInfo(msg='[Launch] nav2_lifecycle_manager has successfully started!')
                ],
            )
        )


        return LaunchDescription([
            use_sim_time_arg,
            slam_config_arg,
            slam_toolbox,
            log_after_slam_start,
            nav2_map_saver,
            log_after_map_saver_start,
            nav2_lifecycle_manager,
            log_after_lifecycle_manager_start
        ])