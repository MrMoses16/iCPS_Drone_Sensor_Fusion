from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'flight_controller_bridge'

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
    description='XRCE-DDS bridge and translator for PX4',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'obstacle_translator = flight_controller_bridge.obstacle_translator:main',
        ],
    },
)
