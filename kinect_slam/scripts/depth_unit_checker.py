#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import numpy as np

class DepthUnitChecker(Node):
    def __init__(self):
        super().__init__('depth_unit_checker')
        self.bridge = CvBridge()
        
        self.depth_sub = self.create_subscription(
            Image,
            '/kinect2/depth/image_raw',
            self.depth_callback,
            10
        )
        
        self.get_logger().info('Depth Unit Checker iniciado - Verificando unidades...')

    def depth_callback(self, msg):
        try:
            depth_image = self.bridge.imgmsg_to_cv2(msg, "32FC1")
            
            # Analizar diferentes escalas posibles
            valid_pixels = depth_image[~np.isnan(depth_image) & ~np.isinf(depth_image)]
            
            if len(valid_pixels) > 0:
                print(f"\n=== ANÁLISIS DE UNIDADES ===")
                print(f"Valor mínimo: {np.min(valid_pixels)}")
                print(f"Valor máximo: {np.max(valid_pixels)}")
                print(f"Valor promedio: {np.mean(valid_pixels)}")
                print(f"Valor mediano: {np.median(valid_pixels)}")
                
                # Verificar si los valores están en milímetros (típico de Kinect)
                if np.median(valid_pixels) > 100:  # Si el valor mediano es > 100, probablemente son mm
                    print("🔍 POSIBLE UNIDAD: MILÍMETROS")
                    print(f"   Conversión a metros: {np.median(valid_pixels)/1000:.2f}m")
                    
                # Verificar percentiles para entender la distribución
                percentiles = np.percentile(valid_pixels, [10, 25, 50, 75, 90])
                print(f"Percentiles: 10%={percentiles[0]:.1f}, 25%={percentiles[1]:.1f}, 50%={percentiles[2]:.1f}, 75%={percentiles[3]:.1f}, 90%={percentiles[4]:.1f}")
                
                # Contar valores en rangos típicos
                in_meters_range = np.sum((valid_pixels > 0.3) & (valid_pixels < 10.0))
                in_mm_range = np.sum((valid_pixels > 300) & (valid_pixels < 10000))
                
                print(f"Valores en rango típico metros (0.3-10m): {in_meters_range}")
                print(f"Valores en rango típico mm (300-10000mm): {in_mm_range}")
                
                if in_mm_range > in_meters_range:
                    print("🎯 CONCLUSIÓN: Los datos están probablemente en MILÍMETROS")
                else:
                    print("🎯 CONCLUSIÓN: Los datos están probablemente en METROS")
                    
        except Exception as e:
            self.get_logger().error(f'Error: {e}')

def main():
    rclpy.init()
    node = DepthUnitChecker()
    
    try:
        # Solo analizar unos pocos mensajes
        for i in range(5):
            rclpy.spin_once(node, timeout_sec=2.0)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()