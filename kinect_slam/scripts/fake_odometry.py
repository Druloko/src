#!/usr/bin/env python3
# fake_odometry.py
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
import tf2_ros
import math

class FakeOdometry(Node):
    def __init__(self):
        super().__init__('fake_odometry')
        
        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        self.tf_broadcaster = tf2_ros.TransformBroadcaster(self)
        
        # Posición inicial
        self.x = 0.0
        self.y = 0.0
        self.th = 0.0
        
        # Publicar a 10Hz
        self.timer = self.create_timer(0.1, self.publish_odometry)
        
        self.get_logger().info('Odometría ficticia iniciada - Movimiento simulado activado')

    def publish_odometry(self):
        # SIMULAR MOVIMIENTO - Cambia estos valores para más/menos movimiento
        self.x += 0.005  # 5mm por iteración en X
        self.y += 0.003  # 3mm por iteración en Y  
        self.th += 0.002  # pequeño giro
        
        # Crear mensaje de odometría
        odom = Odometry()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'
        
        # Posición
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.position.z = 0.0
        
        # Orientación (quaternion desde ángulo de Euler)
        odom.pose.pose.orientation.z = math.sin(self.th / 2.0)
        odom.pose.pose.orientation.w = math.cos(self.th / 2.0)
        
        # Velocidad (simulada)
        odom.twist.twist.linear.x = 0.05  # 5 cm/s
        odom.twist.twist.linear.y = 0.03  # 3 cm/s
        odom.twist.twist.angular.z = 0.02 # ~1.15 grados/s
        
        # Publicar odometría
        self.odom_pub.publish(odom)
        
        # Publicar transformación TF
        t = TransformStamped()
        t.header.stamp = odom.header.stamp
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'
        t.transform.translation.x = self.x
        t.transform.translation.y = self.y
        t.transform.translation.z = 0.0
        t.transform.rotation = odom.pose.pose.orientation
        
        self.tf_broadcaster.sendTransform(t)

def main():
    rclpy.init()
    node = FakeOdometry()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()