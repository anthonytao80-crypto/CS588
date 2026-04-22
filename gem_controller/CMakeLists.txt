cmake_minimum_required(VERSION 3.8)
project(gem_controller)

find_package(ament_cmake REQUIRED)

file(GLOB PYTHON_SCRIPTS "src/*.py")

install(PROGRAMS
  ${PYTHON_SCRIPTS}
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY src
  DESTINATION share/${PROJECT_NAME}
)

install(FILES README.md
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
