from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import TimerAction

def generate_launch_description():
    
    return LaunchDescription([
        # 1. Kinect 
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
        
        # 3. Transformación base_link -> kinect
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
        
        # 5. ODOMETRÍA FICTICIA - NUEVO NODO
        Node(
            package='kinect_slam',
            executable='fake_odometry.py',
            name='fake_odometry',
            output='screen'
        ),
        
        # 6. SLAM - CONFIGURACIÓN OPTIMIZADA PARA VELOCIDAD
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            parameters=[{
                'odom_frame': 'odom',
                'map_frame': 'map', 
                'base_frame': 'base_link',
                'use_scan_matching': True,
                'scan_topic': '/scan',
                
                # PARÁMETROS ACELERADOS:
                'transform_publish_period': 0.01,  # 100Hz (más rápido)
                'map_update_interval': 0.5,        # Actualizar cada 0.5s (en lugar de 2s)
                'minimum_travel_distance': 0.01,   # 1cm mínimo para actualizar
                'minimum_travel_heading': 0.01,    # Menos rotación necesaria
                'resolution': 0.05,                # Resolución del mapa
                'max_laser_range': 10.0,           # Rango menor = más rápido
                'throttle_scans': 1,               # Procesar todos los scans
                'scan_buffer_size': 10,
                'scan_buffer_maximum_scan_distance': 10.0,
                
                # Para entornos más simples/dinámicos:
                'correlation_search_space_dimension': 0.5,
                'correlation_search_space_resolution': 0.01,
                'correlation_search_space_smear_deviation': 0.1
            }],
            output='screen'
        ),
        
        # 7. RViz2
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