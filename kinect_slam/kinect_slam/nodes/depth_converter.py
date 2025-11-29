#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import numpy as np

class DepthConverter(Node):
    def __init__(self):
        super().__init__('depth_converter')
        self.bridge = CvBridge()
        
        # Suscriptor a la imagen original
        self.depth_sub = self.create_subscription(
            Image,
            '/kinect2/depth/image_raw',
            self.depth_callback,
            10
        )
        
        # Publicador de imagen convertida
        self.depth_pub = self.create_publisher(
            Image,
            '/kinect2/depth/image_meters',
            10
        )
        
        self.get_logger().info('Depth Converter iniciado - Convirtiendo mm a metros')

    def depth_callback(self, msg):
        try:
            # Convertir imagen
            depth_image = self.bridge.imgmsg_to_cv2(msg, "32FC1")
            
            # Convertir de mm a metros (dividir entre 1000)
            depth_image_meters = depth_image / 1000.0
            
            # Convertir de vuelta a mensaje
            converted_msg = self.bridge.cv2_to_imgmsg(depth_image_meters, "32FC1")
            converted_msg.header = msg.header
            
            # Publicar
            self.depth_pub.publish(converted_msg)
            
            self.get_logger().info('✅ Imagen convertida publicada en /kinect2/depth/image_meters', throttle_duration_sec=5)
            
        except Exception as e:
            self.get_logger().error(f'Error en conversión: {e}')

def main():
    rclpy.init()
    node = DepthConverter()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()