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
from launch.actions import ExecuteProcess
import os


def generate_launch_description() -> LaunchDescription:
    args = lu.ArgumentContainer()
    args.add_arg('use_sim_time', 'False', description='Use simulation time.', cli=True)
    args.add_arg('log_level', 'info', choices=['debug', 'info', 'warn'], cli=True)
    actions = args.get_launch_actions()

    # Globally set use_sim_time
    use_sim_time = args.use_sim_time
    actions.append(
        SetParameter('use_sim_time', use_sim_time))

    # Navigation
    nav_params_path = lu.get_path('nvblox_examples_bringup', 'config/navigation/carter_nav2.yaml')
    actions.append(SetParametersFromFile(str(nav_params_path)))
    
    # Enabling nav2
    actions.append(
        lu.set_parameter(
            namespace='/local_costmap/local_costmap',
            parameter='plugins',
            value=['nvblox_layer', 'inflation_layer'],
        ))
    actions.append(
        lu.set_parameter(
            namespace='/global_costmap/global_costmap',
            parameter='plugins',
            value=['nvblox_layer', 'inflation_layer'],
        ))
    
    # Force Global Costmap to use odom frame to avoid 3D map->odom transform issues
    actions.append(
        lu.set_parameter(
            namespace='/global_costmap/global_costmap',
            parameter='global_frame',
            value='map',
        ))
    actions.append(
        lu.set_parameter(
            namespace='/local_costmap/local_costmap',
            parameter='global_frame',
            value='map',
        ))
    actions.append(
        lu.set_parameter(
            namespace='/global_costmap/global_costmap',
            parameter='nvblox_layer.nav2_costmap_global_frame',
            value='map',
        ))
    actions.append(
        lu.set_parameter(
            namespace='/local_costmap/local_costmap',
            parameter='nvblox_layer.nav2_costmap_global_frame',
            value='map',
        ))
    actions.append(
        lu.set_parameter(
            namespace='/bt_navigator',
            parameter='global_frame',
            value='map',
        ))

    costmap_topic_name = '/nvblox_node/static_map_slice'

    actions.append(
        lu.set_parameter(
            namespace='/nvblox_node',
            parameter='global_frame',
            value='map',
        ))

    actions.append(
        lu.set_parameter(
            namespace='/global_costmap/global_costmap',
            parameter='nvblox_layer.nvblox_map_slice_topic',
            value=costmap_topic_name,
        ))
    actions.append(
        lu.set_parameter(
            namespace='/local_costmap/local_costmap',
            parameter='nvblox_layer.nvblox_map_slice_topic',
            value=costmap_topic_name,
        ))

    # Running carter navigation
    actions.append(
        lu.include(
            'nav2_bringup',
            'launch/navigation_launch.py',
            launch_arguments={
                'params_file': str(nav_params_path),
                'use_composition': 'False',
                'use_sim_time': use_sim_time,
                'autostart': 'True',
            },
        ))

    # TF Tree for testing without a robot
    # We assume the camera driver/VIO provides odom -> camera_depth_frame
    # We connect base_link to the camera frame so the "robot" moves with the camera.

    # actions.append(lu.static_transform('camera_depth_frame', 'base_link'))
    # actions.append(lu.static_transform('base_link', 'camera_link'))

    # Visualization (RViz)
    # actions.append(
    #     lu.include(
    #         'nav2_bringup',
    #         'launch/rviz_launch.py',
    #         launch_arguments={
    #             'namespace': '',
    #             'use_namespace': 'False',
    #             'use_sim_time': use_sim_time,
    #         }))

    return LaunchDescription(actions)
