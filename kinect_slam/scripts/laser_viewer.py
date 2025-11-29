#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import math

class LaserViewer(Node):
    def __init__(self):
        super().__init__('laser_viewer')
        
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )
        
        self.get_logger().info('Laser Viewer iniciado')

    def scan_callback(self, msg):
        # Contar puntos válidos vs inválidos
        valid_ranges = [r for r in msg.ranges if not math.isinf(r) and not math.isnan(r)]
        invalid_ranges = len(msg.ranges) - len(valid_ranges)
        
        # Estadísticas básicas
        if valid_ranges:
            min_range = min(valid_ranges)
            max_range = max(valid_ranges)
            avg_range = sum(valid_ranges) / len(valid_ranges)
        else:
            min_range = max_range = avg_range = 0.0
        
        print(f"\n--- Laser Scan Info ---")
        print(f"Rango angular: {math.degrees(msg.angle_min):.1f}° to {math.degrees(msg.angle_max):.1f}°")
        print(f"Resolución angular: {math.degrees(msg.angle_increment):.3f}°")
        print(f"Número de puntos: {len(msg.ranges)}")
        print(f"Puntos válidos: {len(valid_ranges)}")
        print(f"Puntos inválidos (inf/nan): {invalid_ranges}")
        print(f"Rango mínimo: {min_range:.2f}m")
        print(f"Rango máximo: {max_range:.2f}m") 
        print(f"Rango promedio: {avg_range:.2f}m")
        print(f"Frame: {msg.header.frame_id}")
        print("-" * 30)

def main():
    rclpy.init()
    node = LaserViewer()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()