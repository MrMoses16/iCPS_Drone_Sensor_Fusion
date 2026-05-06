import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan # We will use LaserScan as a dummy input for now
from px4_msgs.msg import ObstacleDistance

class PX4ObstacleTranslator(Node):
    def __init__(self):
        super().__init__('px4_obstacle_translator')

        # Subscribe to your future sensor fusion output
        # For now, we assume it's outputting a 2D distance array like a LaserScan
        self.fusion_sub = self.create_subscription(
            LaserScan,
            '/sensor_fusion/obstacle_scan',
            self.fusion_callback,
            10
        )

        # Publish DIRECTLY to PX4's uORB topic via XRCE-DDS
        self.px4_obstacle_pub = self.create_publisher(
            ObstacleDistance,
            '/fmu/in/obstacle_distance',
            10
        )

        self.get_logger().info("PX4 Obstacle Translator Initialized.")

    def fusion_callback(self, msg):
        # Create the PX4 native message
        px4_msg = ObstacleDistance()

        # PX4 expects timestamps in microseconds
        px4_msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)

        # PX4 expects distances in centimeters (uint16)
        # We must map the ROS 2 floats (meters) to PX4 integers (cm)
        distances_cm = []
        for dist in msg.ranges:
            if dist < msg.range_min or dist > msg.range_max:
                distances_cm.append(65535) # 65535 means 'no obstacle' in PX4
            else:
                distances_cm.append(int(dist * 100))

        # PX4 ObstacleDistance arrays are exactly 72 elements long (5 degree increments)
        # If your input array is a different size, you must interpolate/bin it here.
        # For safety in this boilerplate, we fill it with 'no obstacle'
        safe_array = [65535] * 72 
        
        # Populate the array (assuming the input is correctly sized for this example)
        for i in range(min(len(distances_cm), 72)):
            safe_array[i] = distances_cm[i]

        px4_msg.distances = safe_array
        px4_msg.increment = 5.0 # Degrees between each array element
        px4_msg.min_distance = int(msg.range_min * 100)
        px4_msg.max_distance = int(msg.range_max * 100)
        px4_msg.angle_offset = 0.0 # Angle of the first element relative to forward
        px4_msg.frame = 0 # 0 = MAV_FRAME_GLOBAL, meaning it's relative to the drone's heading

        # Publish to the flight controller
        self.px4_obstacle_pub.publish(px4_msg)


def main(args=None):
    rclpy.init(args=args)
    node = PX4ObstacleTranslator()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
