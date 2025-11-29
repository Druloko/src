#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import numpy as np

class CheckConvertedImage(Node):
    def __init__(self):
        super().__init__('check_converted_image')
        self.bridge = CvBridge()
        
        # Suscriptor a la imagen CONVERTIDA
        self.converted_sub = self.create_subscription(
            Image,
            '/kinect2/depth/image_meters',
            self.converted_callback,
            10
        )
        
        self.get_logger().info('🔍 Verificando imagen convertida...')

    def converted_callback(self, msg):
        try:
            depth_image = self.bridge.imgmsg_to_cv2(msg, "32FC1")
            valid_pixels = depth_image[~np.isnan(depth_image) & ~np.isinf(depth_image)]
            
            if len(valid_pixels) > 0:
                print(f"\n📐 IMAGEN CONVERTIDA (/kinect2/depth/image_meters):")
                print(f"   Min={np.min(valid_pixels):.3f}m, Max={np.max(valid_pixels):.3f}m, Avg={np.mean(valid_pixels):.3f}m")
                print(f"   Píxeles válidos: {len(valid_pixels)}/{depth_image.size}")
                
                # Verificar línea central (la que usa depth_to_laserscan)
                center_row = depth_image.shape[0] // 2
                center_data = depth_image[center_row, :]
                valid_center = center_data[~np.isnan(center_data) & ~np.isinf(center_data)]
                
                print(f"   Línea central (fila {center_row}): {len(valid_center)}/{len(center_data)} válidos")
                if len(valid_center) > 0:
                    print(f"   Rango línea central: {np.min(valid_center):.3f}m - {np.max(valid_center):.3f}m")
                else:
                    print("   ❌ LÍNEA CENTRAL SIN DATOS VÁLIDOS")
                    
        except Exception as e:
            self.get_logger().error(f'Error: {e}')

def main():
    rclpy.init()
    node = CheckConvertedImage()
    
    try:
        # Verificar varios mensajes
        for i in range(8):
            rclpy.spin_once(node, timeout_sec=1.0)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()