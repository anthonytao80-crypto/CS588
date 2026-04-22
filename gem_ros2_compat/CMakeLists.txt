cmake_minimum_required(VERSION 3.8)
project(gem_ros2_compat)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

ament_python_install_package(rospy PACKAGE_DIR python/rospy)
ament_python_install_package(rospkg PACKAGE_DIR python/rospkg)
ament_python_install_package(ros_numpy PACKAGE_DIR python/ros_numpy)
ament_python_install_package(tf PACKAGE_DIR python/tf)

ament_package()
