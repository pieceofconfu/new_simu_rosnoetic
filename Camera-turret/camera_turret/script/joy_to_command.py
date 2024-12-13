#!/usr/bin/env python
import rospy
from sensor_msgs.msg import Joy
from std_msgs.msg import Float64

# Global variables for the controller
current_yaw = 0.0
current_pitch = 0.0
target_yaw = 0.0
target_pitch = 0.0

# Publishers
pub_yaw = None
pub_pitch = None

# Maximum speed for control
MAX_YAW = 2.0  # Maximum yaw value (+2 and -2)
MAX_PITCH = 2.0  # Maximum pitch value (+2 and -2)

# Smooth transition factor (this makes the movement smoother)
SMOOTH_FACTOR = 0.1  # Between 0 and 1, closer to 0 means slower, 1 means instant response

# Function to update target values based on joystick input
def joy_callback(data):
    """
    Callback to process joystick input and set target yaw and pitch.
    """
    global target_yaw, target_pitch

    # Only update if joystick is being moved
    if data.axes[0] != 0.0 or data.axes[1] != 0.0:
        target_yaw = max(min(data.axes[0], MAX_YAW), -MAX_YAW)  # Horizontal axis (yaw)
        target_pitch = max(min(-data.axes[1], MAX_PITCH), -MAX_PITCH)  # Vertical axis (pitch)

def control_loop():
    """
    Main control loop for smooth motion.
    """
    global current_yaw, current_pitch, target_yaw, target_pitch

    rate = rospy.Rate(100)  # Control loop rate at 100 Hz

    while not rospy.is_shutdown():
        # Smooth transition from current to target yaw and pitch
        current_yaw += (target_yaw - current_yaw) * SMOOTH_FACTOR
        current_pitch += (target_pitch - current_pitch) * SMOOTH_FACTOR

        # Publish the commands
        pub_yaw.publish(current_yaw)
        pub_pitch.publish(current_pitch)

        rospy.loginfo(f"Yaw: {current_yaw:.2f}, Pitch: {current_pitch:.2f}")

        rate.sleep()

def main():
    global pub_yaw, pub_pitch

    # Initialize the node
    rospy.init_node('joy_to_command', anonymous=False)

    # Publishers for yaw and pitch
    pub_yaw = rospy.Publisher('/position_controller1/command', Float64, queue_size=10)
    pub_pitch = rospy.Publisher('/position_controller2/command', Float64, queue_size=10)

    # Subscriber for joystick input
    rospy.Subscriber("joy", Joy, joy_callback)

    rospy.loginfo("Joystick to turret command node started.")

    # Start the control loop
    try:
        control_loop()
    except rospy.ROSInterruptException:
        pass

if __name__ == '__main__':
    main()
