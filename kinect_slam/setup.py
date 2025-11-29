from setuptools import setup
import os
from glob import glob

package_name = 'kinect_slam'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name, f'{package_name}.nodes'],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='druloko',
    maintainer_email='mirandaalmendro@gmail.com',
    description='SLAM with Kinect v2',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'depth_converter = kinect_slam.nodes.depth_converter:main',
        ],
    },
)