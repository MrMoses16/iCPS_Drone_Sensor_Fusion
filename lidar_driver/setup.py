from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'lidar_driver'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='iCPS',
    description='AirSim LiDAR preprocessing and bridge node',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'lidar_processor = lidar_driver.lidar_processor:main',
        ],
    },
)
