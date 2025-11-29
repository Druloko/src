from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import TimerAction

def generate_launch_description():
    
    return LaunchDescription([
        # 1. Kinect primero (SOLO UNA INSTANCIA)
        Node(
            package='kinect2_ros2',
            executable='kinect2_node',
            name='kinect2_node',
            output='screen'
        ),
        
        # 2. Depth Converter
        Node(
            package='kinect_slam',
            executable='depth_converter',
            name='depth_converter',
            output='screen'
        ),
        
        # 3. Transformaciones CRÍTICAS - EN ORDEN CORRECTO
        # map -> odom -> base_link -> kinect
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='map_to_odom',
            arguments=['0', '0', '0', '0', '0', '0', 'map', 'odom']
        ),
        
        Node(
            package='tf2_ros',
            executable='static_transform_publisher', 
            name='odom_to_base_link',
            arguments=['0', '0', '0', '0', '0', '0', 'odom', 'base_link']
        ),
        
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_kinect',
            arguments=['0.15', '0', '0.30', '0', '0', '0', 'base_link', 'kinect2_depth_optical_frame']
        ),
         
        # 4. Depth to Laserscan
        Node(
            package='depthimage_to_laserscan',
            executable='depthimage_to_laserscan_node',
            name='depthimage_to_laserscan',
            remappings=[
                ('depth', '/kinect2/depth/image_meters'),
                ('depth_camera_info', '/kinect2/depth/camera_info'),
            ],
            parameters=[{
                'scan_height': 100,
                'range_min': 0.1,
                'range_max': 20.0,
                'output_frame': 'kinect2_depth_optical_frame',
                'scan_time': 0.033
            }],
            output='screen'
        ), 
        
        # 5. SLAM 
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            parameters=[{
                'odom_frame': 'odom',
                'map_frame': 'map', 
                'base_frame': 'base_link',
                'use_scan_matching': True,
                'scan_topic': '/scan'
            }],
            output='screen'
        ),
        
        # 6. RViz2 con delay
        TimerAction(
            period=5.0,
            actions=[
                Node(
                    package='rviz2',
                    executable='rviz2',
                    name='rviz2',
                    arguments=['-d', '/home/druloko/ros2_kinect_ws/config/slam_config.rviz'],
                    output='screen'
                )
            ]
        ),
    ])