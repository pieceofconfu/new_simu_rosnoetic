#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

# OpenCV için ROS - CV Bridge oluştur
bridge = CvBridge()

# Callback fonksiyonu: Gelen görüntüyü işler
def image_callback(msg):
    # ROS Image mesajını OpenCV formatına dönüştür
    frame = bridge.imgmsg_to_cv2(msg, "bgr8")
    
    # Görüntü boyutlarını al
    height, width, _ = frame.shape
    
    # Crosshair koordinatlarını belirle
    center_x, center_y = width // 2, height // 2
    
    # Crosshair çiz: dikey ve yatay çizgi
    color = (0, 255, 0)  # Yeşil renk
    thickness = 2        # Çizgi kalınlığı
    cv2.line(frame, (center_x, 0), (center_x, height), color, thickness)
    cv2.line(frame, (0, center_y), (width, center_y), color, thickness)
    
    # İşlenmiş görüntüyü göster (isteğe bağlı)
    cv2.imshow("Camera with Crosshair", frame)
    cv2.waitKey(1)

    # İşlenmiş görüntüyü ROS Image mesajına dönüştür ve yayınla
    processed_image = bridge.cv2_to_imgmsg(frame, "bgr8")
    processed_image_pub.publish(processed_image)

# ROS Node'u başlat
rospy.init_node("crosshair_overlay")

# Orijinal görüntüyü dinle
image_sub = rospy.Subscriber("/camera1/image_raw", Image, image_callback)

# İşlenmiş görüntüyü yayınla
processed_image_pub = rospy.Publisher("/camera1/image_with_crosshair", Image, queue_size=1)

# ROS döngüsünü çalıştır
rospy.spin()

# OpenCV penceresini kapat
cv2.destroyAllWindows()
