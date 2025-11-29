#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class KinectViewer(Node):
    def __init__(self):
        super().__init__('kinect_viewer')
        
        # Para convertir mensajes ROS2 a imágenes OpenCV
        self.bridge = CvBridge()
        
        # Suscribirse a las imágenes de color
        self.color_sub = self.create_subscription(
            Image,
            '/kinect2/color/image_raw',
            self.color_callback,
            10
        )
        
        # Suscribirse a las imágenes de profundidad
        self.depth_sub = self.create_subscription(
            Image,
            '/kinect2/depth/image_raw', 
            self.depth_callback,
            10
        )
        
        self.get_logger().info('Kinect Viewer iniciado - Presiona q para salir')

    def color_callback(self, msg):
        try:
            # Convertir mensaje ROS2 a imagen OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            
            # Mostrar imagen
            cv2.imshow('Kinect Color', cv_image)
            cv2.waitKey(1)
            
        except Exception as e:
            self.get_logger().error(f'Error en color: {e}')

    def depth_callback(self, msg):
        try:
            # Convertir mensaje de profundidad
            cv_image = self.bridge.imgmsg_to_cv2(msg, "32FC1")
            
            # Normalizar para visualización
            cv_image_normalized = cv2.normalize(cv_image, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8UC1)
            
            # Aplicar colormap para mejor visualización
            cv_image_colored = cv2.applyColorMap(cv_image_normalized, cv2.COLORMAP_JET)
            
            cv2.imshow('Kinect Depth', cv_image_colored)
            cv2.waitKey(1)
            
        except Exception as e:
            self.get_logger().error(f'Error en depth: {e}')

def main():
    rclpy.init()
    node = KinectViewer()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()