import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
import cv2
from cv_bridge import CvBridge

class ImagePreProcessor(Node):
    def __init__(self):
        super().__init__('image_pre_processor')
        self.bridge = CvBridge()
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        
        self.sub = self.create_subscription(Image, '/airsim/left/raw', self.callback, 10)
        self.pub = self.create_publisher(Image, '/airsim/left/image', 10)

    def callback(self, msg):
        cv_img = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        # Apply CLAHE to help with forest shadows
        enhanced = self.clahe.apply(gray)
        self.pub.publish(self.bridge.cv2_to_imgmsg(enhanced, "mono8"))

def main():
    rclpy.init()
    node = ImagePreProcessor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
