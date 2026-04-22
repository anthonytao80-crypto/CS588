from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    paused = LaunchConfiguration("paused")
    gui = LaunchConfiguration("gui")
    headless = LaunchConfiguration("headless")
    debug = LaunchConfiguration("debug")
    use_sim_time = LaunchConfiguration("use_sim_time")
    world_name = LaunchConfiguration("world_name")
    x = LaunchConfiguration("x")
    y = LaunchConfiguration("y")
    yaw = LaunchConfiguration("yaw")
    velodyne_points = LaunchConfiguration("velodyne_points")

    gazebo_launch = get_package_share_directory("gazebo_ros") + "/launch/gazebo.launch.py"
    gem_vehicle_launch = get_package_share_directory("gem_gazebo") + "/launch/gem_vehicle.launch.py"
    gem_gazebo_share = get_package_share_directory("gem_gazebo")
    rviz_config = get_package_share_directory("gem_launch") + "/config_rviz/customed_view.rviz"
    world_path = PathJoinSubstitution([gem_gazebo_share, "worlds", world_name])

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gazebo_launch),
        launch_arguments={
            "world": world_path,
            "pause": paused,
            "gui": gui,
            "headless": headless,
            "debug": debug,
            "verbose": "false",
        }.items(),
    )

    vehicle = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gem_vehicle_launch),
        launch_arguments={
            "x": x,
            "y": y,
            "yaw": yaw,
            "use_sim_time": use_sim_time,
            "velodyne_points": velodyne_points,
        }.items(),
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen",
        arguments=["-d", rviz_config],
        parameters=[{"use_sim_time": use_sim_time}],
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("paused", default_value="false"),
            DeclareLaunchArgument("use_sim_time", default_value="true"),
            DeclareLaunchArgument("gui", default_value="true"),
            DeclareLaunchArgument("headless", default_value="false"),
            DeclareLaunchArgument("debug", default_value="false"),
            DeclareLaunchArgument("world_name", default_value="example.world"),
            DeclareLaunchArgument("x", default_value="0"),
            DeclareLaunchArgument("y", default_value="0"),
            DeclareLaunchArgument("yaw", default_value="0.0"),
            DeclareLaunchArgument("velodyne_points", default_value="false"),
            gazebo,
            vehicle,
            rviz,
        ]
    )
