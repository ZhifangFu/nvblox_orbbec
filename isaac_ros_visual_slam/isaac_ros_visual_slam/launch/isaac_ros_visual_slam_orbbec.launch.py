# SPDX-FileCopyrightText: NVIDIA CORPORATION & AFFILIATES
# Copyright (c) 2021-2024 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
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

import os
import launch
from ament_index_python.packages import get_package_share_directory
from launch_ros.actions import ComposableNodeContainer, Node
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    """Launch file to bring up visual slam node standalone."""
    visual_slam_node = ComposableNode(
        name='visual_slam_node',
        package='isaac_ros_visual_slam',
        plugin='nvidia::isaac_ros::visual_slam::VisualSlamNode',
        remappings=[#('visual_slam/image_0', '/camera/left_ir/image_raw'),
                    ('visual_slam/image_0', '/camera/orbbec_camera_splitter_node/output/infra_1'),
                    ('visual_slam/camera_info_0', '/camera/left_ir/camera_info'),
                    #('visual_slam/image_1', '/camera/right_ir/image_raw'),
                    ('visual_slam/image_1', '/camera/orbbec_camera_splitter_node/output/infra_2'),
                    ('visual_slam/camera_info_1', '/camera/right_ir/camera_info'),
                    ('visual_slam/imu', '/camera/gyro_accel/sample')],
        parameters=[{
            'num_cameras': 2,
            'multicam_mode': 1,  # stereo/multicam 模式
            'enable_image_denoising': False, #启用后，输入图像会进行去噪。当低光环境导致图像噪点时，可以启用该接口。
            'rectified_images': False,  # 若驱动已发布 rect 图，则改为 True
            'enable_imu_fusion': True, 
            'gyro_noise_density': 0.000244,
            'gyro_random_walk': 0.000019393,
            'accel_noise_density': 0.001862,
            'accel_random_walk': 0.003,
            'calibration_frequency': 200.0, # 	IMU frequency used for generating noise model parameters.
            'image_jitter_threshold_ms': 22.00, # Acceptable time delta between consecutive synced image messages. If the messages exceed the threshold, it might be an indication of message drop from the source.
            'base_frame': 'base_link',
            'imu_frame': 'camera_gyro_optical_frame',
            'camera_optical_frames': [
                'camera_left_ir_optical_frame',
                'camera_right_ir_optical_frame',
            ],
            'enable_slam_visualization': True,
            'enable_landmarks_view': True,
            'enable_observations_view': True,
            'enable_localization_n_mapping': True,
            'save_map_folder_path': '/tmp/map',
            'load_map_folder_path': '/tmp/map',
            'enable_ground_constraint_in_slam': True,
            'force_planar_mode': True,
        }],
    )

    visual_slam_launch_container = ComposableNodeContainer(
        name='visual_slam_launch_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[visual_slam_node],
        output='screen',
    )
    # Static transform between base_link and camera_link
    static_transform_publisher_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_link_to_camera',
        arguments = ['0.1', '0', '0.2', '0', '0', '0', 'base_link', 'camera_link']
    )
    # RViz2 node with realsense visualization config
    # rviz_config_path = os.path.join(
    #     get_package_share_directory('isaac_ros_visual_slam'), 'rviz', 'default.cfg.rviz')
    # rviz_node = Node(
    #     package='rviz2',
    #     executable='rviz2',
    #     name='rviz2_visual_slam',
    #     arguments=['-d', rviz_config_path],
    #     output='screen'
    # )

    return launch.LaunchDescription([
        visual_slam_launch_container,
        static_transform_publisher_node
        # rviz_node
    ])
