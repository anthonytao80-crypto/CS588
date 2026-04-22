cmake_minimum_required(VERSION 3.8)
project(gem_launch)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch config_rviz
  DESTINATION share/${PROJECT_NAME}
)

install(FILES LICENSE
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
