import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from stereo_msgs.msg import DisparityImage
from cv_bridge import CvBridge
import message_filters
import numpy as np
import math

class SimEvaluator(Node):
    def __init__(self):
        super().__init__('sim_evaluator_node')
        self.bridge = CvBridge()

        # We use message_filters to ensure we only compare frames from the exact same timestamp
        self.disp_sub = message_filters.Subscriber(self, DisparityImage, '/disparity')
        # Assuming AirSim publishes its perfect depth map to this topic:
        self.truth_sub = message_filters.Subscriber(self, Image, '/airsim/left/DepthPlanar')

        # Allow a small time difference (slop) for simulation overhead
        self.ts = message_filters.ApproximateTimeSynchronizer([self.disp_sub, self.truth_sub], 10, 0.05)
        self.ts.registerCallback(self.sync_callback)

        self.get_logger().info("Simulation Evaluator Initialized. Awaiting Ground Truth & Disparity...")

    def sync_callback(self, disp_msg, truth_msg):
        # 1. Convert ROS images to OpenCV/NumPy arrays
        # AirSim DepthPlanar is usually 32FC1 (32-bit float, single channel, in meters)
        truth_depth = self.bridge.imgmsg_to_cv2(truth_msg, desired_encoding='32FC1')
        
        # Disparity image is also 32FC1
        disparity_map = self.bridge.imgmsg_to_cv2(disp_msg.image, desired_encoding='32FC1')

        # 2. Convert Disparity to Depth
        # Formula: Z = (focal_length * baseline) / disparity
        focal_length = disp_msg.f
        baseline = disp_msg.t
        
        # Avoid divide-by-zero warnings by masking out zero/invalid disparities
        valid_disp_mask = disparity_map > disp_msg.min_disparity
        
        stereo_depth = np.zeros_like(disparity_map)
        stereo_depth[valid_disp_mask] = (focal_length * baseline) / disparity_map[valid_disp_mask]

        # 3. Create a unified mask to only compare valid pixels
        # Ensure we don't calculate error on the sky (where depth might be infinity)
        valid_truth_mask = (truth_depth > 0.0) & (truth_depth < 100.0) 
        comparison_mask = valid_disp_mask & valid_truth_mask

        # 4. Extract the valid arrays
        valid_stereo = stereo_depth[comparison_mask]
        valid_truth = truth_depth[comparison_mask]

        if len(valid_stereo) == 0:
            self.get_logger().warn("No overlapping valid depth pixels found in this frame.")
            return

        # 5. Calculate Root Mean Square Error (RMSE)
        mse = np.mean((valid_stereo - valid_truth) ** 2)
        rmse = math.sqrt(mse)

        self.get_logger().info(f"Frame Evaluated | Valid Pixels: {len(valid_stereo)} | RMSE: {rmse:.4f} meters")

def main(args=None):
    rclpy.init(args=args)
    node = SimEvaluator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
