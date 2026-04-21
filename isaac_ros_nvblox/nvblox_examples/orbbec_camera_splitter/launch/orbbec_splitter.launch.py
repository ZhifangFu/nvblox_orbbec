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

from typing import List

from isaac_ros_launch_utils.all_types import *
import isaac_ros_launch_utils as lu


def add_cameras(args: lu.ArgumentContainer) -> List[Action]:
    """Adds a realsense splitter for each camera name provided."""

    nodes = []
    name = 'camera'



    nodes.append(ComposableNode(
        namespace=name,
        name='orbbec_camera_splitter_node',
        package='orbbec_camera_splitter',
        plugin='nvblox::OrbbecCameraSplitterNode',
        parameters=[{
            'input_qos': 'SENSOR_DATA',
            'output_qos': 'SENSOR_DATA'
        }],
        remappings=[
            ('input/infra_1', f'/{name}/left_ir/image_raw'),
            ('input/infra_1_metadata', f'/{name}/left_ir/metadata'),
            ('input/infra_2', f'/{name}/right_ir/image_raw'),
            ('input/infra_2_metadata', f'/{name}/right_ir/metadata'),
            ('input/depth', f'/{name}/depth/image_raw'),
            ('input/depth_metadata', f'/{name}/depth/metadata'),
            ('input/pointcloud', f'/{name}/depth/points'),
            ('input/pointcloud_metadata', f'/{name}/depth/metadata'),
        ]))
    return [lu.load_composable_nodes(args.container_name, nodes)]


def generate_launch_description() -> LaunchDescription:
    args = lu.ArgumentContainer()
    args.add_arg('container_name', 'orbbec_splitter')
    args.add_arg('run_standalone', 'True')


    # Adding the cameras
    args.add_opaque_function(add_cameras)
    actions = args.get_launch_actions()
    actions.append(
        lu.component_container(
            args.container_name, condition=IfCondition(lu.is_true(args.run_standalone))))
    return LaunchDescription(actions)
