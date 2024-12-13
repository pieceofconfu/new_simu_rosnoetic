#!/usr/bin/env python

import rospy
from geometry_msgs.msg import Pose
from gazebo_msgs.srv import SpawnModel, SetModelState
from gazebo_msgs.msg import ModelState
import tf
import math
import time
from std_msgs.msg import Float64
from sensor_msgs.msg import Joy
import pygame

# Global değişkenler
current_yaw = 0.0
current_pitch = 0.0
fire_command = False

def yaw_callback(data):
    global current_yaw
    current_yaw = data.data

def pitch_callback(data):
    global current_pitch
    current_pitch = -1 * data.data

def joy_callback(data):
    global fire_command
    # X tuşuna basıldığında mermi fırlatmak için
    fire_command = data.buttons[0] == 1  # X tuşuna basıldığında True olur

def fire_bullet():
    model_name = "bullet_" + str(int(time.time() * 1000))
    model_path = "catkin_ws1/src/Camera-turret/camera_turret/models/bullet/model.sdf"
    spawn_service = rospy.ServiceProxy('/gazebo/spawn_sdf_model', SpawnModel)

    bullet_pose = Pose()
    bullet_pose.position.x = 0.0
    bullet_pose.position.y = 0.0
    bullet_pose.position.z = 1.0

    quaternion = tf.transformations.quaternion_from_euler(0, current_pitch, current_yaw)
    bullet_pose.orientation.x = quaternion[0]
    bullet_pose.orientation.y = quaternion[1]
    bullet_pose.orientation.z = quaternion[2]
    bullet_pose.orientation.w = quaternion[3]

    try:
        with open(model_path, "r") as model_file:
            model_xml = model_file.read()
        spawn_service(model_name, model_xml, "", bullet_pose, "world")
        rospy.loginfo(f"Mermi fırlatıldı: {model_name}")
    except Exception as e:
        rospy.logerr(f"Mermi spawn edilemedi: {e}")

    apply_force_service = rospy.ServiceProxy('/gazebo/set_model_state', SetModelState)
    bullet_velocity = 50.0

    model_state = ModelState()
    model_state.model_name = model_name
    model_state.pose = bullet_pose
    model_state.twist.linear.x = bullet_velocity * math.cos(current_yaw)
    model_state.twist.linear.y = bullet_velocity * math.sin(current_yaw)
    model_state.twist.linear.z = bullet_velocity * math.sin(current_pitch)

    try:
        apply_force_service(model_state)
        rospy.loginfo(f"Kuvvet uygulandı: {model_name}")
    except rospy.ServiceException as e:
        rospy.logerr(f"Kuvvet uygulama hatası: {e}")

def main():
    rospy.init_node('turret_bullet_firer', anonymous=False)

    rospy.Subscriber('/position_controller1/command', Float64, yaw_callback)
    rospy.Subscriber('/position_controller2/command', Float64, pitch_callback)
    rospy.Subscriber('joy', Joy, joy_callback)

    rospy.loginfo("Taret mermi fırlatma sistemi başlatıldı.")

    # Pygame'i başlat
    pygame.init()
    screen = pygame.display.set_mode((800, 600))  # Ekran boyutu
    pygame.mouse.set_visible(False)  # Fareyi gizle
    pygame.event.set_grab(True)  # Fareyi ekran içine kilitle

    rate = rospy.Rate(30)  # 30 Hz
    while not rospy.is_shutdown():
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Sol tıklama
                fire_bullet()
                rospy.sleep(0.5)  # Ateşleme sonrası kısa bir bekleme

        rate.sleep()

if __name__ == '__main__':
    main()

