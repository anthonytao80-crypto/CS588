from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory


def _spawner(controller_name):
    return Node(
        package="controller_manager",
        executable="spawner",
        arguments=[controller_name, "--controller-manager", "/controller_manager"],
        output="screen",
    )


def generate_launch_description():
    namespace = LaunchConfiguration("namespace")
    use_sim_time = LaunchConfiguration("use_sim_time")
    x = LaunchConfiguration("x")
    y = LaunchConfiguration("y")
    z = LaunchConfiguration("z")
    roll = LaunchConfiguration("roll")
    pitch = LaunchConfiguration("pitch")
    yaw = LaunchConfiguration("yaw")
    cmd_timeout = LaunchConfiguration("cmd_timeout")
    velodyne_points = LaunchConfiguration("velodyne_points")

    gem_description_launch = (
        get_package_share_directory("gem_description") + "/launch/gem_description.launch.py"
    )
    gem_gazebo_share = get_package_share_directory("gem_gazebo")

    description = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gem_description_launch),
        launch_arguments={
            "namespace": namespace,
            "use_sim_time": use_sim_time,
            "velodyne_points": velodyne_points,
        }.items(),
    )

    spawn_entity = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=[
            "-topic",
            "robot_description",
            "-entity",
            "gem",
            "-x",
            x,
            "-y",
            y,
            "-z",
            z,
            "-R",
            roll,
            "-P",
            pitch,
            "-Y",
            yaw,
        ],
        output="screen",
    )

    controllers = [
        _spawner("joint_state_broadcaster"),
        _spawner("left_steering_ctrlr"),
        _spawner("right_steering_ctrlr"),
        _spawner("left_front_wheel_ctrlr"),
        _spawner("right_front_wheel_ctrlr"),
        _spawner("left_rear_wheel_ctrlr"),
        _spawner("right_rear_wheel_ctrlr"),
    ]

    ackermann_controller = Node(
        package="gem_gazebo",
        executable="gem_control.py",
        name="gem_ackermann_controller",
        output="screen",
        parameters=[
            gem_gazebo_share + "/config/gem_ackermann_control_params_ros2.yaml",
            {"cmd_timeout": cmd_timeout, "use_sim_time": use_sim_time},
        ],
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("namespace", default_value=""),
            DeclareLaunchArgument("cmd_timeout", default_value="0.5"),
            DeclareLaunchArgument("use_sim_time", default_value="true"),
            DeclareLaunchArgument("x", default_value="0.0"),
            DeclareLaunchArgument("y", default_value="-98.0"),
            DeclareLaunchArgument("z", default_value="0.3"),
            DeclareLaunchArgument("yaw", default_value="0.0"),
            DeclareLaunchArgument("roll", default_value="0.0"),
            DeclareLaunchArgument("pitch", default_value="0.0"),
            DeclareLaunchArgument("velodyne_points", default_value="false"),
            description,
            spawn_entity,
            RegisterEventHandler(
                OnProcessExit(
                    target_action=spawn_entity,
                    on_exit=controllers + [ackermann_controller],
                )
            ),
        ]
    )
