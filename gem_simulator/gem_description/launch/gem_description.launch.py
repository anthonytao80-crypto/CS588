from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, FindExecutable, LaunchConfiguration
from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    namespace = LaunchConfiguration("namespace")
    use_sim_time = LaunchConfiguration("use_sim_time")
    velodyne_points = LaunchConfiguration("velodyne_points")
    laser_points = LaunchConfiguration("laser_points")

    xacro_file = get_package_share_directory("gem_description") + "/urdf/gem.urdf.xacro"
    robot_description = Command(
        [
            FindExecutable(name="xacro"),
            " ",
            xacro_file,
            " ",
            "velodyne_points:=",
            velodyne_points,
            " ",
            "laser_points:=",
            laser_points,
        ]
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("namespace", default_value=""),
            DeclareLaunchArgument("use_sim_time", default_value="true"),
            DeclareLaunchArgument("velodyne_points", default_value="false"),
            DeclareLaunchArgument("laser_points", default_value="false"),
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                namespace=namespace,
                name="robot_state_publisher",
                output="screen",
                parameters=[
                    {
                        "use_sim_time": use_sim_time,
                        "publish_frequency": 30.0,
                        "robot_description": robot_description,
                    }
                ],
            ),
        ]
    )
