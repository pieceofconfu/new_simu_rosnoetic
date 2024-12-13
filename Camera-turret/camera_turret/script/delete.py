#!/usr/bin/env python

import rospy
import time
from gazebo_msgs.srv import DeleteModel
from gazebo_msgs.msg import ModelStates

# Gazebo model durumlarını almak için global değişken
model_states = None

# Model durumu almak için callback fonksiyonu
def model_states_callback(msg):
    global model_states
    model_states = msg

def delete_models_above_x_threshold():
    rospy.init_node('delete_models_above_x', anonymous=True)

    # Gazebo'dan model durumlarını alacak subscriber
    rospy.Subscriber('/gazebo/model_states', ModelStates, model_states_callback)

    # DeleteModel servisini çağıracak servis client'ı
    rospy.wait_for_service('/gazebo/delete_model')
    try:
        delete_model = rospy.ServiceProxy('/gazebo/delete_model', DeleteModel)
        rospy.loginfo("DeleteModel servisi hazır.")

        while not rospy.is_shutdown():
            if model_states:
                rospy.loginfo("Model verileri alındı.")
                num_models = len(model_states.name)
                for i in range(num_models):
                    # 'pose' listesinde olan her model için işlem yap
                    if i < len(model_states.pose):
                        model_x = model_states.pose[i].position.x
                        model_y = model_states.pose[i].position.y
                        model_z = model_states.pose[i].position.z
                    else:
                        model_x = 0.0  # Varsayılan değer
                        model_y = 0.0  # Varsayılan değer
                        model_z = 0.0  # Varsayılan değer

                    model_name = model_states.name[i]

                    # ground_plane ve camera_turret modelleri silinmesin
                    if model_name in ["ground_plane", "camera_turret"]:
                        continue
                    
                    # Eğer x değeri 7.5'in üstündeyse, modeli sil
                    if model_x > 7.5:
                        try:
                            rospy.loginfo(f"Model {model_name} x={model_x}, y={model_y}, z={model_z} ile siliniyor.")
                            delete_model(model_name)
                            rospy.loginfo(f"Model {model_name} silindi.")
                        except rospy.ServiceException as e:
                            rospy.logerr(f"Model silme hatası: {e}")
            else:
                rospy.logwarn("Model verileri alınamadı. Bekleniyor...")

            time.sleep(1)

    except rospy.ServiceException as e:
        rospy.logerr(f"DeleteModel servisi hatası: {e}")

if __name__ == '__main__':
    try:
        delete_models_above_x_threshold()
    except rospy.ROSInterruptException:
        pass
