#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import numpy as np

class VerifyConversion(Node):
    def __init__(self):
        super().__init__('verify_conversion')
        self.bridge = CvBridge()
        
        # Suscriptor a imagen original (mm)
        self.original_sub = self.create_subscription(
            Image,
            '/kinect2/depth/image_raw',
            self.original_callback,
            10
        )
        
        # Suscriptor a imagen convertida (m)
        self.converted_sub = self.create_subscription(
            Image,
            '/kinect2/depth/image_meters',
            self.converted_callback,
            10
        )
        
        self.get_logger().info('🔍 Verification iniciado - Comparando imágenes...')

    def original_callback(self, msg):
        depth_image = self.bridge.imgmsg_to_cv2(msg, "32FC1")
        valid_pixels = depth_image[~np.isnan(depth_image) & ~np.isinf(depth_image)]
        
        if len(valid_pixels) > 0:
            print(f"\n📏 ORIGINAL (mm): Min={np.min(valid_pixels):.1f}, Max={np.max(valid_pixels):.1f}, Avg={np.mean(valid_pixels):.1f}")

    def converted_callback(self, msg):
        depth_image = self.bridge.imgmsg_to_cv2(msg, "32FC1")
        valid_pixels = depth_image[~np.isnan(depth_image) & ~np.isinf(depth_image)]
        
        if len(valid_pixels) > 0:
            print(f"📐 CONVERTIDA (m):  Min={np.min(valid_pixels):.2f}, Max={np.max(valid_pixels):.2f}, Avg={np.mean(valid_pixels):.2f}")
            print("✅ ¡CONVERSIÓN EXITOSA!" if np.max(valid_pixels) < 10.0 else "❌ Problema en conversión")

def main():
    rclpy.init()
    node = VerifyConversion()
    
    try:
        # Solo verificar unos pocos mensajes
        for i in range(10):
            rclpy.spin_once(node, timeout_sec=1.0)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()