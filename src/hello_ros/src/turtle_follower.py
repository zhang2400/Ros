#!/usr/bin/env python3
# 这一行叫 shebang，表示直接执行该文件时使用系统环境中的 python3 解释器。

import math
import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
from geometry_msgs.msg import Twist


class TurtleFollower(Node):
    """让 turtlesim 中的 turtle2 自动跟随 turtle1 的 ROS 2 节点。"""

    def __init__(self):
        # 初始化父类 Node，并把当前节点命名为 turtle_follower。
        # 这个名字会出现在 ros2 node list 等命令的输出中。
        super().__init__('turtle_follower')

        # 保存两只乌龟当前位姿的变量。
        # 刚启动时还没有收到话题消息，所以先设为 None。
        self.turtle1_pose = None
        self.turtle2_pose = None

        # 订阅 turtle1 的位置话题。
        # turtlesim 会不断发布 /turtle1/pose，消息类型是 turtlesim.msg.Pose。
        # 收到消息后会自动调用 self.turtle1_callback。
        # 最后的 10 是 QoS 队列深度，表示最多缓存 10 条还没处理的消息。
        self.create_subscription(Pose, '/turtle1/pose', self.turtle1_callback, 10)

        # 订阅 turtle2 的位置话题，用来知道跟随者自己当前在哪里、朝向哪里。
        self.create_subscription(Pose, '/turtle2/pose', self.turtle2_callback, 10)

        # 创建速度指令发布者。
        # 向 /turtle2/cmd_vel 发布 geometry_msgs.msg.Twist 消息后，
        # turtlesim 中的 turtle2 就会根据线速度和角速度运动。
        self.pub = self.create_publisher(Twist, '/turtle2/cmd_vel', 10)

        # 创建定时器，每 0.05 秒调用一次 self.follow。
        # 0.05 秒约等于 20Hz，也就是每秒计算并发布 20 次跟随指令。
        self.timer = self.create_timer(0.05, self.follow)

    def turtle1_callback(self, msg):
        # 保存 turtle1 最新的位置和朝向。
        # msg.x、msg.y 是平面坐标，msg.theta 是朝向角，单位是弧度。
        self.turtle1_pose = msg

    def turtle2_callback(self, msg):
        # 保存 turtle2 最新的位置和朝向，供 follow() 计算控制量使用。
        self.turtle2_pose = msg

    def follow(self):
        # 如果还没有同时收到 turtle1 和 turtle2 的位姿消息，就无法计算距离和方向。
        # 这种情况通常只会发生在节点刚启动的前几次定时器回调中。
        if self.turtle1_pose is None or self.turtle2_pose is None:
            return

        # 计算从 turtle2 指向 turtle1 的向量。
        # dx 表示 x 方向差值，dy 表示 y 方向差值。
        dx = self.turtle1_pose.x - self.turtle2_pose.x
        dy = self.turtle1_pose.y - self.turtle2_pose.y

        # 根据 dx、dy 计算两只乌龟之间的直线距离。
        distance = math.sqrt(dx * dx + dy * dy)

        # atan2(dy, dx) 计算 turtle2 应该朝向的目标角度。
        # atan2 比 atan 更适合这里，因为它能正确区分四个象限。
        target_angle = math.atan2(dy, dx)

        # 角度误差 = 目标方向 - turtle2 当前朝向。
        angle_error = target_angle - self.turtle2_pose.theta

        # 把角度误差归一化到 [-pi, pi] 范围。 
        # 这样 turtle2 会选择较短的旋转方向，而不是绕一大圈。
        angle_error = math.atan2(math.sin(angle_error), math.cos(angle_error))

        # Twist 是 ROS 中常用的速度消息：
        # linear.x 表示前进/后退的线速度，angular.z 表示绕 z 轴旋转的角速度。
        cmd = Twist()

        # 如果 turtle2 和 turtle1 的距离大于 0.3，就继续跟随。
        # 0.3 是停止距离，避免 turtle2 与 turtle1 完全重合后抖动。
        if distance > 0.2:
            # 距离越远，前进速度越大。
            # 0.8 是线速度比例系数，可以理解为 P 控制器的增益。
            cmd.linear.x = 1.5 * distance

            # 角度误差越大，转向速度越大。
            # 2.0 是角速度比例系数，越大转向越快，但过大可能导致摆动。
            cmd.angular.z = 4.0 * angle_error
        else:
            # 距离足够近时停止前进和旋转。
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0

        # 发布速度指令，让 turtle2 按照上面计算的速度运动。
        self.pub.publish(cmd)


def main():
    # 初始化 rclpy，这是所有 ROS 2 Python 节点启动前必须做的步骤。
    rclpy.init()

    # 创建 TurtleFollower 节点对象。
    node = TurtleFollower()

    try:
        # spin 会让节点持续运行，处理订阅回调、定时器回调等事件。
        # 如果不调用 spin，节点创建后很快就会退出。
        rclpy.spin(node)
    except KeyboardInterrupt:
        # 用户按 Ctrl+C 时会进入这里，安静退出程序。
        pass

    # 销毁节点并关闭 rclpy，释放 ROS 相关资源。
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    # 当这个文件被直接运行时，执行 main()。
    # 如果它被其他 Python 文件 import，则不会自动执行。
    main()
