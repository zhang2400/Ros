#include <chrono>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"
#include "exp3_ros_communication/srv/str_msg.hpp"

using namespace std::chrono_literals;
using std::placeholders::_1;
using std::placeholders::_2;

class NameNode : public rclcpp::Node
{
public:
    NameNode() : Node("name_node")
    {
        this->declare_parameter<std::string>("last_name", "");
        this->declare_parameter<std::string>("first_name", "");

        service_ = this->create_service<exp3_ros_communication::srv::StrMsg>(
            "exp3_service",
            std::bind(&NameNode::handle_service, this, _1, _2)
        );

        client_ = this->create_client<exp3_ros_communication::srv::StrMsg>(
            "exp3_service"
        );

        subscriber_ = this->create_subscription<std_msgs::msg::String>(
            "exp3_topic",
            10,
            std::bind(&NameNode::topic_callback, this, _1)
        );

        RCLCPP_INFO(this->get_logger(), "Name node started!");
    }

private:
    void handle_service(
        const std::shared_ptr<exp3_ros_communication::srv::StrMsg::Request> request,
        std::shared_ptr<exp3_ros_communication::srv::StrMsg::Response> response)
    {
        std::string name = request->name;

        RCLCPP_INFO(this->get_logger(), "Service received name: %s", name.c_str());

        size_t pos = name.find(' ');

        if (pos != std::string::npos)
        {
            response->last_name = name.substr(0, pos);
            response->first_name = name.substr(pos + 1);
        }
        else
        {
            response->last_name = name;
            response->first_name = "";
        }
    }

    void topic_callback(const std_msgs::msg::String::SharedPtr msg)
    {
        RCLCPP_INFO(this->get_logger(), "Topic received: %s", msg->data.c_str());

        if (!client_->wait_for_service(2s))
        {
            RCLCPP_ERROR(this->get_logger(), "Service not available.");
            return;
        }

        auto request =
            std::make_shared<exp3_ros_communication::srv::StrMsg::Request>();

        request->name = msg->data;

        client_->async_send_request(
            request,
            std::bind(&NameNode::service_response_callback, this, std::placeholders::_1)
        );
    }

    void service_response_callback(
        rclcpp::Client<exp3_ros_communication::srv::StrMsg>::SharedFuture future)
    {
        auto response = future.get();

        this->set_parameter(
            rclcpp::Parameter("last_name", response->last_name)
        );

        this->set_parameter(
            rclcpp::Parameter("first_name", response->first_name)
        );

        RCLCPP_INFO(
            this->get_logger(),
            "last_name: %s, first_name: %s",
            response->last_name.c_str(),
            response->first_name.c_str()
        );
    }

    rclcpp::Service<exp3_ros_communication::srv::StrMsg>::SharedPtr service_;
    rclcpp::Client<exp3_ros_communication::srv::StrMsg>::SharedPtr client_;
    rclcpp::Subscription<std_msgs::msg::String>::SharedPtr subscriber_;
};

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);

    auto node = std::make_shared<NameNode>();

    rclcpp::spin(node);

    rclcpp::shutdown();

    return 0;
}