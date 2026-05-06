#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/image.hpp>
#include <cv_bridge/cv_bridge.h>
#include <message_filters/subscriber.h>
#include <message_filters/sync_policies/approximate_time.h>
#include <message_filters/synchronizer.h>

// Include the core ORB_SLAM3 library headers
#include "System.h" 

class ORBSlam3Stereo : public rclcpp::Node {
public:
    ORBSlam3Stereo(ORB_SLAM3::System* pSLAM)
    : Node("orb_slam3_stereo"), m_SLAM(pSLAM) {
        
        // Setup subscribers to the AirSim topics
        sub_left_.subscribe(this, "/airsim/left/image");
        sub_right_.subscribe(this, "/airsim/right/image");

        // Synchronize the images
        sync_.reset(new Sync(SyncPolicy(10), sub_left_, sub_right_));
        sync_->registerCallback(std::bind(&ORBSlam3Stereo::ImageCallback, this, std::placeholders::_1, std::placeholders::_2));
        
        RCLCPP_INFO(this->get_logger(), "ORB_SLAM3 Stereo Wrapper Initialized!");
    }

private:
    void ImageCallback(const sensor_msgs::msg::Image::ConstSharedPtr& msgLeft, const sensor_msgs::msg::Image::ConstSharedPtr& msgRight) {
        // Convert ROS 2 messages to OpenCV Mat
        cv_bridge::CvImageConstPtr cv_ptrLeft;
        cv_bridge::CvImageConstPtr cv_ptrRight;
        try {
            cv_ptrLeft = cv_bridge::toCvShare(msgLeft, sensor_msgs::image_encodings::MONO8);
            cv_ptrRight = cv_bridge::toCvShare(msgRight, sensor_msgs::image_encodings::MONO8);
        } catch (cv_bridge::Exception& e) {
            RCLCPP_ERROR(this->get_logger(), "cv_bridge exception: %s", e.what());
            return;
        }

        // Pass the images and the timestamp to the SLAM engine
        double timestamp = rclcpp::Time(msgLeft->header.stamp).seconds();
        m_SLAM->TrackStereo(cv_ptrLeft->image, cv_ptrRight->image, timestamp);
    }

    ORB_SLAM3::System* m_SLAM;
    message_filters::Subscriber<sensor_msgs::msg::Image> sub_left_;
    message_filters::Subscriber<sensor_msgs::msg::Image> sub_right_;
    typedef message_filters::sync_policies::ApproximateTime<sensor_msgs::msg::Image, sensor_msgs::msg::Image> SyncPolicy;
    std::shared_ptr<message_filters::Synchronizer<SyncPolicy>> sync_;
};

int main(int argc, char **argv) {
    rclcpp::init(argc, argv);

    // You MUST provide the path to the ORB Vocabulary and your YAML settings file
    std::string vocab_path = "/path/to/your/ORBvoc.txt"; 
    std::string settings_path = "/path/to/your/airsim_stereo.yaml";

    // Initialize the ORB_SLAM3 System (STEREO mode, with GUI viewer enabled)
    ORB_SLAM3::System SLAM(vocab_path, settings_path, ORB_SLAM3::System::STEREO, true);

    auto node = std::make_shared<ORBSlam3Stereo>(&SLAM);
    rclcpp::spin(node);
    
    // Cleanly shutdown SLAM to save the map
    SLAM.Shutdown();
    rclcpp::shutdown();

    return 0;
}
