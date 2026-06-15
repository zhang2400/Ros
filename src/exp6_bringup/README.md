# 实验六 ROS2 Humble 自主导航实验

本包用于 TurtleBot3 的 Gazebo 仿真、SLAM 建图、地图保存和 Nav2 自主导航。

## 1. 编译并加载环境

```bash
cd ~/workspace/ros
colcon build --packages-select exp6_bringup
source install/setup.bash
```

## 2. 启动 Gazebo 仿真

终端 1：

```bash
ros2 launch exp6_bringup gazebo.launch.py
```

## 3. 启动 SLAM 建图

终端 2：

```bash
source ~/workspace/ros/install/setup.bash
ros2 launch exp6_bringup slam.launch.py
```

## 4. 键盘控制建图

终端 3：

```bash
source ~/workspace/ros/install/setup.bash
ros2 run turtlebot3_teleop teleop_keyboard
```

保持终端 3 激活，用键盘控制小车运动，让激光雷达扫描完整环境。

常用按键：

- `w` 前进
- `x` 后退
- `a` 左转
- `d` 右转
- `s` 停止

## 5. 保存地图

终端 4：

```bash
source ~/workspace/ros/install/setup.bash
ros2 run nav2_map_server map_saver_cli -f ~/map
```

保存后会生成：

- `~/map.pgm`
- `~/map.yaml`

## 6. 启动自主导航

关闭终端 2 的 SLAM 和终端 3 的键盘控制，保留终端 1 的 Gazebo。

终端 4：

```bash
source ~/workspace/ros/install/setup.bash
ros2 launch exp6_bringup navigation.launch.py map:=$HOME/map.yaml
```

在 RViz 中：

1. 点击 `2D Pose Estimate`，在小车当前位置附近拖拽设置初始位姿。
2. 点击 `Nav2 Goal`，在地图上拖拽设置目标点。
3. 小车会自动规划路径并在 Gazebo 中运动。

如果一开始地图和机器人没有完全对齐，重复设置几次初始位姿，再发送目标点。

## 常见问题

如果 Gazebo 提示 `Address already in use` 或实体已经存在，说明旧 Gazebo 没关干净：

```bash
pkill -f gzserver
pkill -f gzclient
pkill -f gazebo
```

然后重新启动 Gazebo。

如果终端里出现 `/spawn_entity` 等待信息，不要马上关闭。虚拟机第一次启动 Gazebo 可能较慢，本包会延迟生成机器人并等待最长 120 秒。

键盘控制不要用 `ros2 launch` 包起来运行，`turtlebot3_teleop` 需要直接连接当前终端：

```bash
ros2 run turtlebot3_teleop teleop_keyboard
```
