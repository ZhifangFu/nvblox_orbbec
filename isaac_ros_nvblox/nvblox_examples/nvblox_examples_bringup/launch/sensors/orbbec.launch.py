# SPDX-FileCopyrightText: NVIDIA CORPORATION & AFFILIATES
# Copyright (c) 2024 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# SPDX-License-Identifier: Apache-2.0
from isaac_ros_launch_utils.all_types import *
import isaac_ros_launch_utils as lu

from nvblox_ros_python_utils.nvblox_launch_utils import NvbloxCamera
from nvblox_ros_python_utils.nvblox_constants import NVBLOX_CONTAINER_NAME

from launch_ros.parameter_descriptions import ParameterValue  # 新增
from launch.substitutions import Command, TextSubstitution

ORBBEC_CAMERA_NAME = 'camera'   # 与驱动默认 namespace 一致

def generate_launch_description() -> LaunchDescription:
    args = lu.ArgumentContainer()
    args.add_arg('container_name', NVBLOX_CONTAINER_NAME)
    args.add_arg('run_standalone', 'False')
    actions = args.get_launch_actions()

    # 1. Robot State Publisher：加载 Orbbec URDF
    xacro_path = lu.get_path('orbbec_description', 'urdf/test_gemini336L.urdf.xacro')
    actions.append(
        Node(
            package='robot_state_publisher',
            namespace=ORBBEC_CAMERA_NAME,
            executable='robot_state_publisher',
            name='orbbec_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': ParameterValue(
                    Command([
                        'xacro', ' ', str(xacro_path),
                        ' ', 'camera_name:=', ORBBEC_CAMERA_NAME
                    ]),
                    value_type=str
                )
            }]
        )
    )

    # 2. Orbbec 相机 component（ROS 2 官方驱动）
    orbbec_node = ComposableNode(
        package='orbbec_camera',
        namespace=ORBBEC_CAMERA_NAME,
        name='orbbec_camera_node',
        plugin='orbbec_camera::OBCameraNode',
        parameters=[lu.get_path('nvblox_examples_bringup',
                               'config/sensors/orbbec_gemini2L.yaml')],
        # remappings=[('depth/image', 'depth/depth_registered'),
        #             ('depth/camera_info', 'depth/camera_info')]
    )

    # 3. 放进同一个 component_container
    actions.append(
        lu.component_container(args.container_name,
                              condition=IfCondition(lu.is_true(args.run_standalone))))
    actions.append(lu.load_composable_nodes(args.container_name, [orbbec_node]))

    return LaunchDescription(actions)