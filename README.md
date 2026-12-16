# new_simu_rosnoetic

**new_simu_rosnoetic**, **DART** projesinin **2024–2025** dönemi için hazırlanmış **ROS Noetic + Gazebo** tabanlı iki eksenli kamera tareti ve hareketli balon hedef simülasyon ortamıdır. Depo, bir Catkin çalışma alanının `src/` dizini olarak doğrudan kullanılacak şekilde düzenlenmiştir ve taret altyapısı [DAguirreAg/Camera-turret](https://github.com/DAguirreAg/Camera-turret) projesi temel alınarak genişletilmiştir.

---

## Sistem Mimarisi

Simülasyon ortamı üç temel bölümden oluşur:

1. **Gazebo Dünyası ve 2 Eksenli Kamera Tareti (`Camera-turret/camera_turret`):** `camera_turret.urdf` ile tanımlanan pan/tilt (`mobileBase_joint`, `camera_joint`) kamera tareti, `gazebo_ros_control` üzerinden pozisyon kontrolcüleriyle sürülür ve `/camera1/image_raw` başlığından sanal kamera görüntüsü yayınlar.
2. **Hareketli Balon Hedefleri (`balloon_simulation_2024-2025/22_ball_simu`):** 22 adet kırmızı/mavi ve büyük/orta/küçük balonu `/gazebo/set_model_state` üzerinden tanımlı yörüngelerde hareket ettiren Python 3 düğümleri.
3. **Kontrol, Nişangâh ve Atış Betikleri (`Camera-turret/camera_turret/script`):** Tareti joystick, fare veya klavye ile kontrol etme, kamera görüntüsüne nişangâh (crosshair) ekleme, Gazebo içinde mermi fırlatma (`bullet.py` / `bullet_mouse.py`) ve menzil dışındaki modelleri temizleme araçları.

```mermaid
flowchart LR
    CTRL["Kontrol Girişi (Joystick / Fare / Klavye)"] -->|"Float64 komutları"| POS["position_controller1 & 2"]
    POS --> GAZ["Gazebo Simülasyonu (camera_turret + new_simu.world)"]
    BAL["22 Balon Betiği (new_balloons_simu.sh)"] -->|"/gazebo/set_model_state"| GAZ
    FIRE["Atış Betiği (bullet.py / bullet_mouse.py)"] -->|"/gazebo/spawn_sdf_model & set_model_state"| GAZ
    GAZ -->|"/camera1/image_raw"| OVL["camera_overlay.py (Crosshair)"]
    OVL -->|"/camera1/image_with_crosshair"| VIEW["OpenCV / ROS Görselleştirme"]
    GAZ -->|"/gazebo/model_states"| DEL["delete.py (x > 7.5 Temizleyici)"]
```

---

## Depo Yapısı

| Dizin / Dosya | Açıklama |
| :--- | :--- |
| `balloon_simulation_2024-2025/22_ball_simu/` | 22 farklı renk ve boyuttaki balonu (`big`, `medium`, `small` – `red`/`blue`) hareket ettiren Python betikleri ve toplu başlatıcı `new_balloons_simu.sh`. |
| `Camera-turret/camera_turret/` | Ana ROS + Gazebo simülasyon paketi (`urdf`, `worlds`, `models`, `script`, `controllers.yaml`, `.launch` dosyaları). |
| `Camera-turret/camera_turret_3D_printer/` | Orijinal `Camera-turret` projesinden gelen fiziksel 3D baskı taretin Arduino servo kontrol ve ROS paketi. |
| `Camera-turret/STL files/` | Fiziksel kamera taretinin 3D yazıcı parçaları (`base.stl`, `cover.stl`, `vertical_holder.stl`, `camera_holder_*.stl`). |
| `Camera-turret/images/` | Gazebo simülasyonu, elektronik devre ve montaj görselleri. |

### Launch Dosyaları (`Camera-turret/camera_turret/`)

| Dosya | Açıklama |
| :--- | :--- |
| `new_simu.launch` | Ana DART simülasyonu: `new_simu.world` dünyasını, tareti, pozisyon kontrolcülerini, `joy_node`, `camera_overlay.py`, `image_view` ve `rqt_graph` düğümlerini başlatır. |
| `8_balloons_move.launch` | `8_balloons.world` dünyası ile taret ve `joy_to_command.py` düğümünü başlatır. |
| `balloon.launch` | `balloon.world` tek balon dünyası ile taret ve `joy_to_command.py` düğümünü başlatır. |
| `launchMe.launch` | Boş Gazebo dünyasında (`empty_world`) temel kamera taretini başlatır. |

### Kontrol ve Yardımcı Betikler (`Camera-turret/camera_turret/script/`)

| Betik | Görevi |
| :--- | :--- |
| `camera_overlay.py` | `/camera1/image_raw` görüntüsüne yeşil nişangâh (crosshair) çizer, OpenCV penceresinde gösterir ve `/camera1/image_with_crosshair` olarak yayınlar. |
| `joy_to_command.py` | `joy` mesajlarından (`axes[6]`, `axes[7]`, sıfırlama `buttons[9]`) yatay/dikey taret açı komutları üretir. |
| `mouse_control.py` | `pygame` penceresi üzerinden fare hareketleriyle `/position_controller1/command` (yaw) ve `/position_controller2/command` (pitch) kontrolü sağlar. |
| `keyboard_reader.py` & `keyboard_to_command.py` | Klavye tuşlarını (`8`: yukarı, `2`: aşağı, `4`: sol, `6`: sağ, `0`: sıfırla) `keys_pressed` üzerinden taret komutlarına çevirir. |
| `bullet.py` | Joystick tetik düğmesiyle (`buttons[0]`) taretin mevcut yaw/pitch doğrultusunda Gazebo içine `bullet` SDF modeli oluşturup `50.0` hızında fırlatır. |
| `bullet_mouse.py` | `bullet.py` ile aynı atış mekanizmasını `pygame` penceresinde fare sol tıklamasıyla tetikler. |
| `delete.py` | `/gazebo/model_states` verisini izler; `ground_plane` ve `camera_turret` dışında `x > 7.5` eşiğini geçen modelleri `/gazebo/delete_model` ile siler. |
| `set_location_of_balloon.py` | Belirtilen Gazebo modelini girilen `(x, y, z)` koordinatına taşır. |
| `turning_ballons.py` | Belirtilen Gazebo modelini sürekli kapalı bir yörüngede döndürür. |

---

## Gereksinimler

- **Ubuntu 20.04** + **ROS Noetic** + **Gazebo**
- Gerekli ROS paketleri:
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
- Python 3 paketleri (fare kontrolü ve kamera işleme için): `opencv-python`, `pygame`

---

## Kurulum ve Çalıştırma

Mevcut bir Catkin çalışma alanınızla çakışmaması için bu depoyu ayrı bir çalışma alanının `src` klasörü olarak kurmanız önerilir:

### 1. Çalışma Alanını Oluşturun ve Derleyin
```bash
mkdir -p ~/catkin_ws1
cd ~/catkin_ws1
git clone https://github.com/pieceofconfu/new_simu_rosnoetic.git src
catkin_make
source devel/setup.bash
```

### 2. Ana Simülasyonu Başlatın
```bash
roslaunch camera_turret new_simu.launch
```

### 3. 22 Hareketli Balonu Başlatın (Yeni Terminalde)
```bash
source ~/catkin_ws1/devel/setup.bash
cd ~/catkin_ws1/src/balloon_simulation_2024-2025/22_ball_simu
chmod +x new_balloons_simu.sh
./new_balloons_simu.sh
```

### 4. İsteğe Bağlı Ek Düğümler
```bash
# Nişangâhlı kamera görüntüsünü ayrı çalıştırmak için (new_simu.launch zaten başlatır)
rosrun camera_turret camera_overlay.py

# Fare ile taret kontrolü
rosrun camera_turret mouse_control.py

# Fare sol tık veya joystick ile mermi atışı
rosrun camera_turret bullet_mouse.py
# veya
rosrun camera_turret bullet.py

# Menzil dışı (x > 7.5) mermileri / modelleri temizleme
rosrun camera_turret delete.py
```

---

## Bilinen Noktalar ve Geliştirme Notları

- **Mermi SDF dosya yolu (`bullet.py` / `bullet_mouse.py`):** Mermi modeli göreceli olarak `"catkin_ws1/src/Camera-turret/camera_turret/models/bullet/model.sdf"` yolundan okunmaktadır. Komut `~` dışındaki bir dizinden çalıştırıldığında dosya bulunamayabilir; `rospkg.RosPack().get_path('camera_turret')` kullanılması önerilir.
- **Yorum satırındaki düğümler (`new_simu.launch`):** `bullet.py` ve `joy_to_command.py` düğümleri `new_simu.launch` içinde yorum satırındadır; otomatik başlatmak isterseniz yorumu kaldırabilirsiniz.
- **Shebang uyumluluğu:** `Camera-turret/camera_turret/script/` altındaki bazı betiklerde `#!/usr/bin/env python` bulunmaktadır; ROS Noetic (Python 3) ortamında çalıştırırken gerekirse `#!/usr/bin/env python3` olarak güncelleyin ve `chmod +x` izni verin.
- **Balon betiklerinin CPU kullanımı:** `new_balloons_simu.sh`, 22 Python betiğini arka planda (`&`) eşzamanlı başlatır ve betiklerde döngü gecikmesi (`rospy.Rate`) bulunmamaktadır. Simülasyon sonrasında arka plan süreçlerini `pkill -f "_ball_"` benzeri bir komutla kapatmanız önerilir.
- **Klasör adı düzeltmesi:** Eski notlarda `balloon_simu_2024-2025` olarak geçen klasörün depodaki gerçek adı `balloon_simulation_2024-2025` şeklindedir.

---

## Atıf ve Lisans

Taret URDF, Gazebo yapılandırması ve 3D yazıcı dosyaları [DAguirreAg/Camera-turret](https://github.com/DAguirreAg/Camera-turret) projesine dayanmaktadır (bkz. `Camera-turret/LICENSE`).
