cmake_minimum_required(VERSION 3.8)
project(gem_gazebo)

find_package(ament_cmake REQUIRED)

file(GLOB PYTHON_SCRIPTS "scripts/*.py")

install(PROGRAMS
  ${PYTHON_SCRIPTS}
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY config launch media models worlds
  DESTINATION share/${PROJECT_NAME}
)

install(FILES LICENSE
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
