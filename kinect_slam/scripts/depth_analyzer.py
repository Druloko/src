#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import numpy as np
import cv2

class DepthAnalyzer(Node):
    def __init__(self):
        super().__init__('depth_analyzer')
        self.bridge = CvBridge()
        
        self.depth_sub = self.create_subscription(
            Image,
            '/kinect2/depth/image_raw',
            self.depth_callback,
            10
        )
        
        self.get_logger().info('Depth Analyzer iniciado')

    def depth_callback(self, msg):
        try:
            # Convertir imagen de profundidad
            depth_image = self.bridge.imgmsg_to_cv2(msg, "32FC1")
            
            # Analizar datos
            valid_pixels = np.sum(~np.isnan(depth_image) & ~np.isinf(depth_image))
            total_pixels = depth_image.size
            
            if valid_pixels > 0:
                min_val = np.nanmin(depth_image)
                max_val = np.nanmax(depth_image)
                mean_val = np.nanmean(depth_image)
                
                print(f"\n--- Depth Image Analysis ---")
                print(f"Resolución: {depth_image.shape[1]}x{depth_image.shape[0]}")
                print(f"Píxeles válidos: {valid_pixels}/{total_pixels} ({valid_pixels/total_pixels*100:.1f}%)")
                print(f"Rango de profundidad: {min_val:.2f}m - {max_val:.2f}m")
                print(f"Profundidad promedio: {mean_val:.2f}m")
                
                # Mostrar línea central (la que usa depth_to_laserscan)
                center_row = depth_image.shape[0] // 2
                center_data = depth_image[center_row, :]
                valid_center = np.sum(~np.isnan(center_data) & ~np.isinf(center_data))
                print(f"Línea central (fila {center_row}): {valid_center}/{depth_image.shape[1]} píxeles válidos")
                
            else:
                print("❌ IMAGEN DE PROFUNDIDAD SIN DATOS VÁLIDOS")
                
        except Exception as e:
            self.get_logger().error(f'Error: {e}')

def main():
    rclpy.init()
    node = DepthAnalyzer()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()