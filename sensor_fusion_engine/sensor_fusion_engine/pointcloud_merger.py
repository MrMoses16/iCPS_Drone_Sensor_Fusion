import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2

class PointCloudMerger(Node):
    def __init__(self):
        super().__init__('pointcloud_merger')

        # Subscribe to LiDAR output (from your lidar_driver workspace)
        self.lidar_sub = self.create_subscription(
            PointCloud2,
            '/sensor_fusion/lidar/pointcloud',
            self.lidar_callback,
            10
        )

        # Subscribe to Stereo Disparity PointCloud (from your stereo_vision workspace)
        # Note: Isaac ROS will output a PointCloud2 if configured correctly.
        self.stereo_sub = self.create_subscription(
            PointCloud2,
            '/stereo_vision_pipeline/pointcloud',
            self.stereo_callback,
            10
        )

        # The single funnel topic that goes into OctoMap
        self.merged_pub = self.create_publisher(
            PointCloud2,
            '/sensor_fusion/merged_pointcloud',
            10
        )

        self.get_logger().info("PointCloud Merger Initialized. Funneling data to OctoMap...")

    def lidar_callback(self, msg):
        # Pass the LiDAR cloud straight to the funnel
        self.merged_pub.publish(msg)

    def stereo_callback(self, msg):
        # Pass the Stereo cloud straight to the funnel
        # OctoMap is smart enough to ingest multiple clouds on the same topic 
        # as long as their TF (Transform) frames are correct!
        self.merged_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = PointCloudMerger()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
