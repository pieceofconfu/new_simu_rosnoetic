# new_simu_rosnoetic

**new_simu_rosnoetic** is a **ROS Noetic + Gazebo** simulation environment developed for the **DART (Dumlupınar Ar-Ge Takımı)** **2024–2025** air-defense project. It models a two-axis (pan/tilt) camera turret tracking 22 dynamically moving balloon targets. The repository is structured to drop directly into a Catkin workspace's `src/` folder and extends [DAguirreAg/Camera-turret](https://github.com/DAguirreAg/Camera-turret).

---

## System Architecture

The simulation environment consists of three main components:

1. **Gazebo World & 2-Axis Camera Turret (`Camera-turret/camera_turret`):** Defines the URDF pan/tilt turret (`camera_turret.urdf`, joints `mobileBase_joint` and `camera_joint`), drives both axes with `gazebo_ros_control` position controllers, and streams simulated video on `/camera1/image_raw`.
2. **Moving Balloon Targets (`balloon_simulation_2024-2025/22_ball_simu`):** Python 3 nodes animating 22 red/blue targets across small, medium, and large sizes along defined trajectories via `/gazebo/set_model_state`.
3. **Control, Crosshair Overlay & Projectile Scripts (`Camera-turret/camera_turret/script`):** Nodes for joystick, mouse, and keyboard teleoperation, real-time crosshair rendering, Gazebo projectile firing (`bullet.py` / `bullet_mouse.py`), and out-of-range model cleanup.

```mermaid
flowchart LR
    CTRL["Operator Input (Joystick / Mouse / Keyboard)"] -->|"Float64 commands"| POS["position_controller1 & 2"]
    POS --> GAZ["Gazebo Simulation (camera_turret + new_simu.world)"]
    BAL["22 Balloon Scripts (new_balloons_simu.sh)"] -->|"/gazebo/set_model_state"| GAZ
    FIRE["Firing Script (bullet.py / bullet_mouse.py)"] -->|"/gazebo/spawn_sdf_model & set_model_state"| GAZ
    GAZ -->|"/camera1/image_raw"| OVL["camera_overlay.py (Crosshair)"]
    OVL -->|"/camera1/image_with_crosshair"| VIEW["OpenCV / ROS Viewer"]
    GAZ -->|"/gazebo/model_states"| DEL["delete.py (x > 7.5 Cleanup)"]
```

---

## Repository Structure

| Directory / File | Description |
| :--- | :--- |
| `balloon_simulation_2024-2025/22_ball_simu/` | Python motion scripts for 22 colored/sized balloons (`big`, `medium`, `small` — `red`/`blue`) and batch launcher `new_balloons_simu.sh`. |
| `Camera-turret/camera_turret/` | Core ROS + Gazebo package (`urdf`, `worlds`, `models`, `script`, `controllers.yaml`, `.launch` files). |
| `Camera-turret/camera_turret_3D_printer/` | Arduino servo control and ROS package for the physical 3D-printed turret from upstream `Camera-turret`. |
| `Camera-turret/STL files/` | 3D-printable turret STL parts (`base.stl`, `cover.stl`, `vertical_holder.stl`, `camera_holder_*.stl`). |
| `Camera-turret/images/` | Gazebo setup, electronics wiring, and assembly reference images. |

### Launch Files (`Camera-turret/camera_turret/`)

| File | Description |
| :--- | :--- |
| `new_simu.launch` | Primary DART simulation: spawns `new_simu.world`, the camera turret, position controllers, `joy_node`, `camera_overlay.py`, `image_view`, and `rqt_graph`. |
| `8_balloons_move.launch` | Launches `8_balloons.world` with the turret and `joy_to_command.py`. |
| `balloon.launch` | Launches the single-balloon `balloon.world` scenario with `joy_to_command.py`. |
| `launchMe.launch` | Spawns the base camera turret inside `empty_world`. |

### Control & Utility Scripts (`Camera-turret/camera_turret/script/`)

| Script | Responsibility |
| :--- | :--- |
| `camera_overlay.py` | Draws a green crosshair onto `/camera1/image_raw`, previews in OpenCV, and publishes `/camera1/image_with_crosshair`. |
| `joy_to_command.py` | Maps `joy` messages (`axes[6]`, `axes[7]`, reset `buttons[9]`) to pan/tilt angular setpoints. |
| `mouse_control.py` | Uses a `pygame` window to control `/position_controller1/command` (yaw) and `/position_controller2/command` (pitch) with mouse movement. |
| `keyboard_reader.py` & `keyboard_to_command.py` | Converts keyboard keys (`8`: up, `2`: down, `4`: left, `6`: right, `0`: reset) over `keys_pressed` into turret commands. |
| `bullet.py` | Spawns a `bullet` SDF projectile on joystick trigger (`buttons[0]`) and launches it at velocity `50.0` along the current turret orientation. |
| `bullet_mouse.py` | Triggers the same projectile firing mechanism via left mouse click inside `pygame`. |
| `delete.py` | Monitors `/gazebo/model_states` and removes models passing `x > 7.5` (excluding `ground_plane` and `camera_turret`) via `/gazebo/delete_model`. |
| `set_location_of_balloon.py` | Relocates a specified Gazebo model to target `(x, y, z)` coordinates. |
| `turning_ballons.py` | Moves a specified Gazebo model continuously along a closed loop. |

---

## Requirements

- **Ubuntu 20.04** + **ROS Noetic** + **Gazebo**
- Required ROS packages:
  ```bash
  sudo apt update
  sudo apt install \
    ros-noetic-gazebo-ros-pkgs \
    ros-noetic-gazebo-ros-control \
    ros-noetic-joint-state-controller \
    ros-noetic-effort-controllers \
    ros-noetic-position-controllers \
    ros-noetic-joy \
    ros-noetic-image-view \
    ros-noetic-rqt-graph \
    ros-noetic-cv-bridge
  ```
- Python 3 packages (for mouse teleop and OpenCV overlay): `opencv-python`, `pygame`

---

## Setup & Running

To avoid conflicts with an existing Catkin workspace, clone this repository directly as the `src` folder of a dedicated workspace:

### 1. Create and Build the Workspace
```bash
mkdir -p ~/catkin_ws1
cd ~/catkin_ws1
git clone https://github.com/pieceofconfu/new_simu_rosnoetic.git src
catkin_make
source devel/setup.bash
```

### 2. Launch the Main Simulation
```bash
roslaunch camera_turret new_simu.launch
```

### 3. Start the 22 Moving Balloons (in a New Terminal)
```bash
source ~/catkin_ws1/devel/setup.bash
cd ~/catkin_ws1/src/balloon_simulation_2024-2025/22_ball_simu
chmod +x new_balloons_simu.sh
./new_balloons_simu.sh
```

### 4. Optional Auxiliary Nodes
```bash
# Standalone crosshair overlay (already launched by new_simu.launch)
rosrun camera_turret camera_overlay.py

# Mouse-based turret control
rosrun camera_turret mouse_control.py

# Projectile firing via mouse click or joystick
rosrun camera_turret bullet_mouse.py
# or
rosrun camera_turret bullet.py

# Out-of-range (x > 7.5) projectile/model cleanup
rosrun camera_turret delete.py
```

---

## Known Notes & Development Tips

- **Bullet SDF relative path (`bullet.py` / `bullet_mouse.py`):** The bullet model path is currently resolved relative to `"catkin_ws1/src/Camera-turret/camera_turret/models/bullet/model.sdf"`. Running from outside `$HOME` may fail to locate the file; using `rospkg.RosPack().get_path('camera_turret')` is recommended.
- **Commented nodes in `new_simu.launch`:** `bullet.py` and `joy_to_command.py` are commented out by default; uncomment them to launch automatically.
- **Python 3 shebangs:** Some scripts under `Camera-turret/camera_turret/script/` use `#!/usr/bin/env python`. On ROS Noetic (Python 3), update to `#!/usr/bin/env python3` and ensure `chmod +x` if needed.
- **Balloon script CPU usage:** `new_balloons_simu.sh` spawns 22 background Python processes concurrently without `rospy.Rate` throttling. Clean up background scripts after simulation using `pkill -f "_ball_"`.

---

## Attribution & License

The base turret URDF, Gazebo setup, and 3D-printer STL assets are derived from [DAguirreAg/Camera-turret](https://github.com/DAguirreAg/Camera-turret) (see `Camera-turret/LICENSE`).
