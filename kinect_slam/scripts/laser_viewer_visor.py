#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

class LaserVisualizer(Node):
    def __init__(self):
        super().__init__('laser_visualizer')
        
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )
        
        # Configurar gráfico
        self.fig, self.ax = plt.subplots(subplot_kw={'projection': 'polar'})
        self.ax.set_theta_direction(-1)  # Sentido horario
        self.ax.set_theta_offset(math.pi/2)  # 0° apunta hacia arriba
        self.ax.set_title('Laser Scan en Tiempo Real')
        self.ax.grid(True)
        
        # Inicializar datos vacíos
        self.angles = np.linspace(0, 2*math.pi, 512)
        self.ranges = np.full(512, 0.0)
        self.scatter = self.ax.scatter([], [], s=10, c='red', alpha=0.7)
        
        self.get_logger().info('Laser Visualizer iniciado - Cerrando la ventana para salir')

    def scan_callback(self, msg):
        # Convertir datos del laser
        angles = []
        ranges = []
        
        for i, r in enumerate(msg.ranges):
            if not math.isinf(r) and not math.isnan(r) and msg.range_min <= r <= msg.range_max:
                angle = msg.angle_min + i * msg.angle_increment
                angles.append(angle)
                ranges.append(r)
        
        # Actualizar gráfico
        if angles and ranges:
            self.scatter.set_offsets(np.c_[angles, ranges])
            self.ax.set_ylim(0, max(ranges) * 1.1)
            plt.draw()
            plt.pause(0.001)
            
            print(f"Puntos válidos: {len(ranges)}/{len(msg.ranges)} - Rango máximo: {max(ranges):.2f}m")
        else:
            print("❌ TODOS LOS PUNTOS SON INVÁLIDOS (NaN/inf/fuera de rango)")

def main():
    rclpy.init()
    node = LaserVisualizer()
    
    try:
        # Usar non-blocking spin
        while plt.fignum_exists(node.fig.number):
            rclpy.spin_once(node, timeout_sec=0.1)
    except Exception as e:
        print(f"Error: {e}")
    finally:
        node.destroy_node()
        rclpy.shutdown()
        plt.close('all')

if __name__ == '__main__':
    main()