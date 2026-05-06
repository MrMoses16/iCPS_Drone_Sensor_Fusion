import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Pose, Point, Quaternion, Twist, Vector3
from airsim_interfaces.msg import EnvironmentState
from airsim_interfaces.srv import ResetSimulation
import airsim
import math

class AirSimStatePublisher(Node):
    def __init__(self):
        super().__init__('airsim_state_publisher')
        
        # Get parameters
        self.declare_parameter('update_rate_hz', 50.0)
        self.declare_parameter('vehicle_name', 'MyDrone')
        self.update_rate = self.get_parameter('update_rate_hz').value
        self.vehicle_name = self.get_parameter('vehicle_name').value

        # Connect to AirSim
        self.get_logger().info("Attempting to connect to AirSim RPC...")
        self.client = airsim.MultirotorClient()
        self.client.confirmConnection()
        self.client.enableApiControl(True)
        self.get_logger().info("Connected to AirSim successfully!")

        # 1. Setup ROS 2 Publisher for Kinematics
        self.odom_pub = self.create_publisher(Odometry, '/airsim/odom_local', 10)

        # 2. Setup ROS 2 Publisher for your Custom Environment Message
        self.env_pub = self.create_publisher(EnvironmentState, '/airsim/environment', 10)

        # 3. Setup ROS 2 Service Server for your Custom Reset Service
        self.reset_srv = self.create_service(ResetSimulation, '/airsim/reset', self.reset_callback)

        # Create a timer to poll AirSim at the specified Hz
        timer_period = 1.0 / self.update_rate
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def reset_callback(self, request, response):
        """This function runs whenever another node calls the /airsim/reset service"""
        self.get_logger().info("Reset simulation requested...")
        try:
            self.client.reset()
            self.client.enableApiControl(True) # Re-enable API control after a reset
            response.success = True
            response.message = "AirSim reset successfully!"
        except Exception as e:
            response.success = False
            response.message = f"Failed to reset AirSim: {str(e)}"
            self.get_logger().error(response.message)
            
        return response

    def timer_callback(self):
        # --- FETCH AND PUBLISH KINEMATICS ---
        try:
            kinematics = self.client.simGetGroundTruthKinematics(vehicle_name=self.vehicle_name)
        except Exception as e:
            self.get_logger().error(f"Failed to fetch state from AirSim: {e}")
            return

        odom_msg = Odometry()
        odom_msg.header.stamp = self.get_clock().now().to_msg()
        odom_msg.header.frame_id = "odom"
        odom_msg.child_frame_id = "base_link"

        # Position (NED to ENU conversion)
        odom_msg.pose.pose.position.x = kinematics.position.y_val  # East
        odom_msg.pose.pose.position.y = kinematics.position.x_val  # North
        odom_msg.pose.pose.position.z = -kinematics.position.z_val # Up

        # Orientation
        odom_msg.pose.pose.orientation.x = kinematics.orientation.x_val
        odom_msg.pose.pose.orientation.y = kinematics.orientation.y_val
        odom_msg.pose.pose.orientation.z = kinematics.orientation.z_val
        odom_msg.pose.pose.orientation.w = kinematics.orientation.w_val

        # Linear Velocity
        odom_msg.twist.twist.linear.x = kinematics.linear_velocity.y_val
        odom_msg.twist.twist.linear.y = kinematics.linear_velocity.x_val
        odom_msg.twist.twist.linear.z = -kinematics.linear_velocity.z_val

        self.odom_pub.publish(odom_msg)

        # --- PUBLISH ENVIRONMENT STATE ---
        env_msg = EnvironmentState()
        env_msg.header.stamp = self.get_clock().now().to_msg()
        # You can expand this later to actually pull weather data from AirSim, 
        # but for now, we publish a zeroed-out state to keep the topic active.
        env_msg.wind_speed_x = 0.0
        env_msg.wind_speed_y = 0.0
        env_msg.wind_speed_z = 0.0
        env_msg.rain_level = 0.0
        env_msg.fog_level = 0.0
        
        self.env_pub.publish(env_msg)


def main(args=None):
    rclpy.init(args=args)
    node = AirSimStatePublisher()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
