cmake_minimum_required(VERSION 3.8)
project(orb_slam3_ros2)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic -std=c++14)
endif()

# ==============================================================================
# 1. DEFINE EXTERNAL ORB_SLAM3 PATH
# WARNING: Change this to the exact path of your compiled ORB_SLAM3 directory!
set(ORB_SLAM3_DIR "/home/krist/ORB_SLAM3")
# ==============================================================================

# Find ROS 2 packages
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(cv_bridge REQUIRED)
find_package(message_filters REQUIRED)

# Find OpenCV (Required for cv_bridge and ORB_SLAM)
find_package(OpenCV REQUIRED)

# Include Directories
include_directories(
  include
  ${ORB_SLAM3_DIR}/include
  ${ORB_SLAM3_DIR}/Thirdparty/Pangolin/include
  ${ORB_SLAM3_DIR}/Thirdparty/Eigen
  ${OpenCV_INCLUDE_DIRS}
)

# Create the executable
add_executable(stereo_node src/stereo_node.cpp)

# Link the ROS 2 libraries, OpenCV, and the compiled ORB_SLAM3.so file
target_link_libraries(stereo_node
  ${ORB_SLAM3_DIR}/lib/libORB_SLAM3.so
  ${ORB_SLAM3_DIR}/Thirdparty/DBoW2/lib/libDBoW2.so
  ${ORB_SLAM3_DIR}/Thirdparty/g2o/lib/libg2o.so
  ${OpenCV_LIBS}
)

ament_target_dependencies(stereo_node
  rclcpp
  sensor_msgs
  cv_bridge
  message_filters
)

# Install rules so ROS 2 can find the executable and config files
install(TARGETS stereo_node
  DESTINATION lib/${PROJECT_NAME})

install(DIRECTORY launch config
  DESTINATION share/${PROJECT_NAME})

ament_package()
