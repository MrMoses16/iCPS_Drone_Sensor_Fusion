from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'depth_evaluator'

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
    description='Depth evaluation package',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'sim_evaluator = depth_evaluator.sim_evaluator:main',
            'field_evaluator = depth_evaluator.field_evaluator:main',
        ],
    },
)
