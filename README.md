# rover4ws_teleop_keyboard
A ROS2 package implementing a teleoperation node for mobile robots, and mainly used for the four wheels steering Archimede rover


## Dependencies
### Python dependecies
(Also listed in *pkgs_python_requirements.txt* of the [*archimede_rover*](https://github.com/unitsSpaceLab/archimede_rover/tree/ros2_lyrical) repo)

* pynput


## Installation
change <ros2_ws> with name of the ROS2 workspace
```
cd ~/<ros2_ws>/src
git clone -b ros2_lyrical https://github.com/unitsSpaceLab/rover4ws_teleop_keyboard.git
cd ..
colcon build --symlink-install
# or: colcon build --symlink-install --packages-select robot4ws_teleop_keyboard
```


## Usage
The basic command is

```ros2 launch robot4ws_teleop_keyboard teleop.launch.py ```


## Notes
- The launch file invokes the p314Venv python virtual environment with archimede dependencies, check and update the absolute path for it.

- The package is based on pynput keyboard listener which, in some cases, might not capture the keyboard when some applications are in focus. Check [this](https://community.frame.work/t/solved-pynput-module-not-working-properly-on-framework-with-ubuntu-22-04/27548) for more info.
