from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 1. Kinect2 Node
        Node(
            package='kinect2_ros2',
            executable='kinect2_node',
            name='kinect2_node',
            output='screen'
        ),
        
        # 2. Transformaciones básicas
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_kinect',
            arguments=['0.15', '0', '0.30', '0', '0', '0', 'base_link', 'kinect2_depth_optical_frame']
        ),
        
        # 3. Convertir depth image a laserscan
        Node(
            package='depthimage_to_laserscan',
            executable='depthimage_to_laserscan_node',
            name='depthimage_to_laserscan',
            remappings=[
                ('image', '/kinect2/depth/image_raw'),
                ('camera_info', '/kinect2/depth/camera_info'),
                ('scan', '/scan')
            ],
            parameters=[{
                'output_frame_id': 'kinect2_depth_optical_frame',
                'scan_height': 10,
                'scan_time': 0.033,
                'range_min': 0.1,
                'range_max': 10.0,
                'angle_min': -3.1416 / 2,  # -90°
                'angle_max': 3.1416 / 2,   # 90°
            }]
        ),
    ])
