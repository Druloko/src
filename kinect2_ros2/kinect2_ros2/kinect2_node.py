#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from cv_bridge import CvBridge
import cv2
import numpy as np
import pylibfreenect2 as fn2
import time

class Kinect2Node(Node):
    def __init__(self):
        super().__init__('kinect2_node')
        
        self.bridge = CvBridge()
        self.frame_count = 0
        self.kinect_initialized = False
        
        # Publicadores
        self.color_pub = self.create_publisher(Image, '/kinect2/color/image_raw', 10)
        self.depth_pub = self.create_publisher(Image, '/kinect2/depth/image_raw', 10)
        self.color_info_pub = self.create_publisher(CameraInfo, '/kinect2/color/camera_info', 10)
        self.depth_info_pub = self.create_publisher(CameraInfo, '/kinect2/depth/camera_info', 10)
        
        self.get_logger().info('Iniciando nodo Kinect2...')
        self.initialize_kinect()

    def initialize_kinect(self):
        try:
            self.get_logger().info('Buscando dispositivos Kinect2...')
            self.fn = fn2.Freenect2()
            num_devices = self.fn.enumerateDevices()
            
            if num_devices == 0:
                self.get_logger().error('No se encontraron dispositivos Kinect2')
                return
                
            self.get_logger().info(f'Encontrados {num_devices} dispositivos Kinect2')
            
            serial = self.fn.getDeviceSerialNumber(0)
            self.device = self.fn.openDevice(serial)
            
            types = fn2.FrameType.Color | fn2.FrameType.Depth
            self.listener = fn2.SyncMultiFrameListener(types)
            
            self.device.setColorFrameListener(self.listener)
            self.device.setIrAndDepthFrameListener(self.listener)
            self.device.start()
            
            self.kinect_initialized = True
            self.capture_timer = self.create_timer(0.033, self.capture_and_publish)
            self.get_logger().info('✅ Kinect2 inicializado correctamente')
            
        except Exception as e:
            self.get_logger().error(f'Error inicializando Kinect2: {str(e)}')

    def capture_and_publish(self):
        if not self.kinect_initialized:
            return
            
        try:
            frames = self.listener.waitForNewFrame()
            
            # Procesar color
            color_frame = frames["color"]
            color_image = color_frame.asarray()
            if color_image.shape[2] == 4:
                color_image = cv2.cvtColor(color_image, cv2.COLOR_BGRA2BGR)
            
            color_msg = self.bridge.cv2_to_imgmsg(color_image, "bgr8")
            color_msg.header.stamp = self.get_clock().now().to_msg()
            color_msg.header.frame_id = "kinect2_color_optical_frame"
            self.color_pub.publish(color_msg)
            
            # Procesar profundidad
            depth_frame = frames["depth"]
            depth_image = depth_frame.asarray()
            
            depth_msg = self.bridge.cv2_to_imgmsg(depth_image.astype(np.float32), "32FC1")
            depth_msg.header.stamp = color_msg.header.stamp
            depth_msg.header.frame_id = "kinect2_depth_optical_frame"
            self.depth_pub.publish(depth_msg)
            
            # Información de cámara
            color_info = self.create_camera_info(color_msg.header, "color")
            depth_info = self.create_camera_info(depth_msg.header, "depth")
            
            self.color_info_pub.publish(color_info)
            self.depth_info_pub.publish(depth_info)
            
            self.frame_count += 1
            if self.frame_count % 30 == 0:
                self.get_logger().info(f'Frames: {self.frame_count}')
            
            self.listener.release(frames)
            
        except Exception as e:
            self.get_logger().error(f'Error capturando frames: {str(e)}', throttle_duration_sec=5.0)

    def create_camera_info(self, header, camera_type):
        info = CameraInfo()
        info.header = header
        
        if camera_type == "color":
            info.width = 1920
            info.height = 1080
            info.distortion_model = "plumb_bob"
            info.d = [0.0, 0.0, 0.0, 0.0, 0.0]
            info.k = [1060.0, 0.0, 960.0, 0.0, 1060.0, 540.0, 0.0, 0.0, 1.0]
            info.r = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
            info.p = [1060.0, 0.0, 960.0, 0.0, 0.0, 1060.0, 540.0, 0.0, 0.0, 0.0, 1.0, 0.0]
        else:
            info.width = 512
            info.height = 424
            info.distortion_model = "plumb_bob"
            info.d = [0.0, 0.0, 0.0, 0.0, 0.0]
            info.k = [365.0, 0.0, 256.0, 0.0, 365.0, 212.0, 0.0, 0.0, 1.0]
            info.r = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
            info.p = [365.0, 0.0, 256.0, 0.0, 0.0, 365.0, 212.0, 0.0, 0.0, 0.0, 1.0, 0.0]
        
        return info

    def destroy_node(self):
        self.get_logger().info('Apagando nodo Kinect2...')
        if hasattr(self, 'device') and self.kinect_initialized:
            self.device.stop()
            self.device.close()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = Kinect2Node()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Interrupción por teclado')
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()
