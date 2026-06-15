#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"

#include <algorithm>

class CarControl : public rclcpp::Node
{
public:
    CarControl()
    : Node("exp5_control")
    {
        sub_ = create_subscription<geometry_msgs::msg::Twist>(
            "/turtle1/cmd_vel",
            10,
            std::bind(
                &CarControl::callback,
                this,
                std::placeholders::_1
            )
        );

        pub_ =
            create_publisher<geometry_msgs::msg::Twist>(
                "/cmd_vel",
                10
            );
    }

private:

    void callback(
        const geometry_msgs::msg::Twist::SharedPtr msg
    )
    {
        geometry_msgs::msg::Twist car_cmd;

        car_cmd.linear.x =
            std::clamp(msg->linear.x * 0.7, -0.4, 0.4);

        car_cmd.angular.z =
            std::clamp(msg->angular.z * 0.8, -1.2, 1.2);

        pub_->publish(car_cmd);
    }

    rclcpp::Subscription<
        geometry_msgs::msg::Twist>::SharedPtr sub_;

    rclcpp::Publisher<
        geometry_msgs::msg::Twist>::SharedPtr pub_;
};

int main(int argc,char ** argv)
{
    rclcpp::init(argc,argv);

    rclcpp::spin(
        std::make_shared<CarControl>()
    );

    rclcpp::shutdown();

    return 0;
}
