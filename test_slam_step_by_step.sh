#!/bin/bash

echo "🚀 Iniciando prueba SLAM paso a paso..."

# Terminal 1: Kinect2 Node
echo "1. Iniciando Kinect2..."
gnome-terminal -- bash -c "ros2 run kinect2_ros2 kinect2_node; exec bash"

sleep 3

# Terminal 2: Transformaciones TF
echo "2. Iniciando transformaciones..."
gnome-terminal -- bash -c "ros2 launch kinect_slam kinect_tf.launch.py; exec bash"

sleep 2

# Terminal 3: RTAB-Map
echo "3. Iniciando RTAB-Map SLAM..."
gnome-terminal -- bash -c "ros2 launch kinect_slam rtabmap.launch.py; exec bash"

sleep 5

echo "✅ Sistema SLAM iniciado"
echo "📊 Verificando temas..."

# Verificar temas
ros2 topic list | grep -E "(kinect2|rtabmap|map|scan|tf)"

echo "🎯 Para visualizar: ros2 run rviz2 rviz2"