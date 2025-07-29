from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'robot4ws_teleop_keyboard'

setup(
    name=package_name,
    version='1.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Simone Cottiga, Matteo Caruso',
    maintainer_email='simone.cottiga@phd.units.it, matteo.caruso@phd.units.it',
    author='Simone Cottiga, Matteo Caruso',
    author_email='simone.cottiga@phd.units.it, matteo.caruso@phd.units.it',
    description='This is an example of a ROS based application. It implements a custom tele-operation node for controlling mobile robots',
    license='GPLv3',
    tests_require=['py_test'],
    entry_points={
        'console_scripts':[
            'teleop_keyboard = robot4ws_teleop_keyboard.teleop:main',
        ],
    },
)
