#!/usr/bin/env bash

set -e

WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

source /opt/ros/humble/setup.bash

export ROS_HOME="${WORKSPACE_DIR}/.ros"
export ROS_LOG_DIR="${WORKSPACE_DIR}/log/ros"
export COLCON_DEFAULTS_FILE="${WORKSPACE_DIR}/colcon_defaults.yaml"
mkdir -p "${ROS_HOME}" "${ROS_LOG_DIR}"

if [ -f "${WORKSPACE_DIR}/install/setup.bash" ]; then
  source "${WORKSPACE_DIR}/install/setup.bash"
fi
