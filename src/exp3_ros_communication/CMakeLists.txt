cmake_minimum_required(VERSION 3.8)
project(exp3_ros_communication)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# 生成服务
rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/StrMsg.srv"
)

# 添加节点
add_executable(name_node
  src/name_node.cpp
)

ament_target_dependencies(name_node
  rclcpp
  std_msgs
)

# ROS2 Humble 新版要求，替换 rosidl_target_interfaces
rosidl_get_typesupport_target(rosidl_typesupport_cpp_target ${PROJECT_NAME} "rosidl_typesupport_cpp")
target_link_libraries(name_node ${rosidl_typesupport_cpp_target})

install(TARGETS
  name_node
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()