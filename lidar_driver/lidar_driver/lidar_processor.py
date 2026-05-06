import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2

class LidarProcessor(Node):
    def __init__(self):
        super().__init__('lidar_processor')
        
        # Subscribe to the default AirSim LiDAR topic
        # Note: 'MyDrone' should match the VehicleName in your AirSim settings.json
        self.sub = self.create_subscription(
            PointCloud2,
            '/airsim_node/MyDrone/lidar/Lidar1', 
            self.listener_callback,
            10)
            
        # Publish the cleaned/processed pointcloud to the internal workspace topic
        self.pub = self.create_publisher(
            PointCloud2, 
            '/sensor_fusion/lidar/pointcloud', 
            10)
            
        self.get_logger().info("LiDAR Processor Node Initialized. Awaiting AirSim data...")

    def listener_callback(self, msg):
        # TODO: Add point cloud filtering here later if needed
        # (e.g., stripping out points that hit the drone's own frame)
        
        # Standardize the frame_id so it links properly to your TF tree
        msg.header.frame_id = "lidar_link" 
        
        # Pass the data along to the fusion engine
        self.pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = LidarProcessor()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
