cmake_minimum_required(VERSION 3.8)
project(gem_lane_detection)

find_package(ament_cmake REQUIRED)

file(GLOB PYTHON_SCRIPTS "src/*.py")

install(PROGRAMS
  ${PYTHON_SCRIPTS}
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY launch src
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
