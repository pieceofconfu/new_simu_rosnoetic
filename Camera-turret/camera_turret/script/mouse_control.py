#!/usr/bin/env python
import rospy
from std_msgs.msg import Float64
import pygame

# Publisher tanımları
pub_yaw = None
pub_pitch = None

# Kontrol parametreleri
MOUSE_SENSITIVITY = 0.005  # Fare hassasiyeti

def mouse_control():
    """
    Mouse hareketlerini takip ederek taretin yatay ve dikey eksenlerde hareketini sağlar.
    """
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)

    yaw = 0.0
    pitch = 0.0

    while not rospy.is_shutdown():
        pygame.event.pump()  # Pygame olaylarını işler

        # Fare hareketlerini al
        dx, dy = pygame.mouse.get_rel()  # Göreceli hareketi alır

        # Yaw ve Pitch değerlerini güncelle
        yaw += -dx * MOUSE_SENSITIVITY
        pitch += dy * MOUSE_SENSITIVITY

        # Yayınla
        pub_yaw.publish(yaw)
        pub_pitch.publish(pitch)

        rospy.loginfo(f"Yaw: {yaw:.2f}, Pitch: {pitch:.2f}")
        rospy.sleep(0.01)  # Döngü hızını ayarlar (isteğe bağlı)

def main():
    global pub_yaw, pub_pitch

    # ROS node başlat
    rospy.init_node('mouse_direct_control', anonymous=False)

    # Publisher oluştur
    pub_yaw = rospy.Publisher('/position_controller1/command', Float64, queue_size=10)
    pub_pitch = rospy.Publisher('/position_controller2/command', Float64, queue_size=10)

    rospy.loginfo("Mouse ile taret kontrol başlatıldı.")

    try:
        mouse_control()
    except rospy.ROSInterruptException:
        pass
    finally:
        pygame.quit()

if __name__ == '__main__':
    main()
