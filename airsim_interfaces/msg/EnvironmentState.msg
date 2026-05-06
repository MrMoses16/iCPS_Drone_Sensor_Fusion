# EnvironmentState.msg
std_msgs/Header header

# Wind velocities in m/s
float32 wind_speed_x
float32 wind_speed_y
float32 wind_speed_z

# Weather conditions (0.0 to 1.0)
float32 rain_level
float32 fog_level
