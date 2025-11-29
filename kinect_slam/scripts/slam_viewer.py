#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid, MapMetaData
from geometry_msgs.msg import PoseWithCovarianceStamped
import time

class SlamViewer(Node):
    def __init__(self):
        super().__init__('slam_viewer')
        
        # Suscribirse al mapa
        self.map_sub = self.create_subscription(
            OccupancyGrid,
            '/map',
            self.map_callback,
            10
        )
        
        # Suscribirse a la pose
        self.pose_sub = self.create_subscription(
            PoseWithCovarianceStamped,
            '/pose', 
            self.pose_callback,
            10
        )
        
        # Contadores y estado
        self.map_received = False
        self.pose_received = False
        self.start_time = time.time()
        
        self.get_logger().info('SLAM Viewer iniciado - Esperando datos...')

    def map_callback(self, msg):
        if not self.map_received:
            self.get_logger().info('✅ MAPA RECIBIDO POR PRIMERA VEZ!')
            self.map_received = True
            
        print(f"\n--- Mapa Info ---")
        print(f"Tamaño: {msg.info.width} x {msg.info.height}")
        print(f"Resolución: {msg.info.resolution} m/pixel")
        print(f"Origen: ({msg.info.origin.position.x:.2f}, {msg.info.origin.position.y:.2f})")
        
        # Analizar datos del mapa
        unknown_cells = msg.data.count(-1)
        free_cells = msg.data.count(0)
        occupied_cells = sum(1 for x in msg.data if x > 0)
        
        print(f"Celdas desconocidas: {unknown_cells}")
        print(f"Celdas libres: {free_cells}")
        print(f"Celdas ocupadas: {occupied_cells}")
        print("-" * 30)

    def pose_callback(self, msg):
        if not self.pose_received:
            self.get_logger().info('✅ POSE RECIBIDA POR PRIMERA VEZ!')
            self.pose_received = True
            
        pose = msg.pose.pose
        print(f"\n--- Pose Actual ---")
        print(f"Posición: ({pose.position.x:.2f}, {pose.position.y:.2f}, {pose.position.z:.2f})")
        print(f"Orientación: ({pose.orientation.x:.3f}, {pose.orientation.y:.3f}, {pose.orientation.z:.3f}, {pose.orientation.w:.3f})")
        print(f"Frame: {msg.header.frame_id}")
        print("-" * 30)
        
        # Verificar estado general
        elapsed = time.time() - self.start_time
        if elapsed > 10:  # Después de 10 segundos
            if not self.map_received:
                self.get_logger().warning('❌ Aún no se recibe mapa después de 10 segundos')
            if not self.pose_received:
                self.get_logger().warning('❌ Aún no se recibe pose después de 10 segundos')

def main():
    rclpy.init()
    node = SlamViewer()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()