from setuptools import setup

package_name = 'kinect2_ros2'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='druloko',
    maintainer_email='tu@email.com',
    description='ROS2 node for Kinect v2 with pylibfreenect2',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'kinect2_node = kinect2_ros2.kinect2_node:main',
        ],
    },
)
