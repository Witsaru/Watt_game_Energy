import sys
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QGroupBox, QSpinBox)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont, QPixmap

import serial_contronller as sc

class PlayerWidget(QGroupBox):
    """
    คลาสสำหรับสร้าง UI ของแต่ละ Player (เพื่อให้โค้ดนำไปใช้ซ้ำได้ง่าย)
    """
    def __init__(self, player_id, initial_minutes=3):
        super().__init__(f"Player {player_id}")
        # self.time_left = 180  # ตั้งเวลาไว้ที่ 180 วินาที (3 นาที)
        self.time_left = initial_minutes * 60  
        self.initial_time = self.time_left # เก็บค่าเวลาเริ่มต้นไว้ใช้ตอน Reset
        self.watt_value = 0   # ค่าเริ่มต้นของ Watt
        self.is_playing = False

        self.eram = []

        # self.device = sc.Raed_serial()
        # self.device.check_serial()


        # self.data_watt = 0
        
        # ตัวจัดการเวลา (QTimer)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)

        # self.serial_timer = QTimer(self)
        # self.serial_timer.timeout.connect(self.read_watt_continuously)

        
        self.initUI()

    def initUI(self):
        # self.setMinimumSize(220, 200)
        layout = QVBoxLayout()

        # 1. ป้ายแสดงค่า Watt
        self.watt_label = QLabel(f"Points: {self.watt_value} W")
        self.watt_label.setFont(QFont("Arial", 40, QFont.Weight.Bold))
        self.watt_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.watt_label.setStyleSheet("color: #0078D7;") # สีน้ำเงิน
        layout.addWidget(self.watt_label)

        # 2. ป้ายแสดงเวลา (Countdown)
        self.timer_label = QLabel("03:00")
        self.timer_label.setFont(QFont("Arial", 35, QFont.Weight.Bold))
        self.timer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.timer_label.setStyleSheet("color: #D13438;") # สีแดง
        layout.addWidget(self.timer_label)

        # 3. จัดกลุ่มปุ่มกด Start, Stop, Reset
        btn_layout = QHBoxLayout()
        self.btn_start = QPushButton("Start")
        self.btn_start.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        self.btn_start.setStyleSheet("background-color: #5dfc88; color: white;")
        self.btn_stop = QPushButton("Stop")
        self.btn_stop.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        self.btn_stop.setStyleSheet("background-color: #D13438; color: white;")
        self.btn_reset = QPushButton("Reset")
        self.btn_reset.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        self.btn_reset.setStyleSheet("background-color: #ffe838; color: white;")

        # ผูกปุ่มกับฟังก์ชัน
        self.btn_start.clicked.connect(self.start_timer)
        self.btn_stop.clicked.connect(self.stop_timer)
        self.btn_reset.clicked.connect(self.reset_timer)

        self.btn_start.setFixedSize(120, 60)  # กว้าง 80 พิกเซล, สูง 40 พิกเซล
        self.btn_stop.setFixedSize(120, 60)
        self.btn_reset.setFixedSize(120, 60)

        btn_layout.addWidget(self.btn_start)
        btn_layout.addWidget(self.btn_stop)
        btn_layout.addWidget(self.btn_reset)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def start_timer(self):
        if not self.timer.isActive() and self.time_left > 0:
            self.timer.start(1000) # ให้ทำงานทุกๆ 1000 มิลลิวินาที (1 วินาที)
            self.is_playing = True
            # if self.device.read_serial():
            #     self.data_watt = self.device.read_serial()
            #     self.serial_timer.start(100)

    def stop_timer(self):
        self.timer.stop()
        self.is_playing = False
        # self.serial_timer.stop()

    def reset_timer(self):
        self.timer.stop()
        self.is_playing = False
        # self.serial_timer.stop()
        self.time_left = self.initial_time # กลับไปที่ 3 นาที
        self.eram.clear()
        self.update_watt(0)
        self.update_display()

    def update_timer(self):
        if self.time_left > 0:
            self.time_left -= 1
            self.update_display()
        else:
            self.timer.stop()
            self.is_playing = False

    def update_display(self):
        # คำนวณนาทีและวินาที
        mins, secs = divmod(self.time_left, 60)
        self.timer_label.setText(f"{mins:02d}:{secs:02d}")

    # ฟังก์ชันสำหรับอัปเดตค่า Watt จากโปรแกรมหลัก (สามารถเรียกใช้ภายหลังได้)
    def update_watt(self, value):
        self.watt_value = value
        self.watt_label.setText(f"Watt: {self.watt_value:.2f} W")

    def change_initial_time(self, minutes):
        self.timer.stop()
        self.initial_time = minutes * 60
        self.time_left = self.initial_time
        self.update_display()


class MainWindow(QWidget):
    """
    หน้าต่างหลักของโปรแกรม ที่รวบรวม Player ทั้ง 3 คน และปุ่ม Global Reset
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Watt Game")
        self.resize(700, 250)
        self.initUI()

        self.device = sc.Raed_serial(PORT="COM11")
        self.device.check_serial()

        self.data_watt = 0

        self.serial_timer = QTimer(self)
        self.serial_timer.timeout.connect(self.distribute_watt_data)
        self.serial_timer.start(100)

    def initUI(self):
        main_layout = QVBoxLayout()

        top_bar_widget = QWidget()
        top_bar_layout = QHBoxLayout(top_bar_widget)

        self.logo_label = QLabel()

        # ใส่ชื่อไฟล์โลโก้ของคุณตรงนี้ (เช่น "logo.jpg" หรือ "logo.png")
        pixmap = QPixmap("C:/Users/domba/Documents/test_ui_Qt6/watt_power_microcontroller/src/DPU_CITE2.png")

        # ถ้ามีไฟล์รูป จะทำการย่อขนาดให้พอดี (เช่น กว้าง/สูง ไม่เกิน 80px)
        if not pixmap.isNull():
            scaled_pixmap = pixmap.scaled(400, 400, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.logo_label.setPixmap(scaled_pixmap)
        else:
            self.logo_label.setText("LOGO1") # ถ้าหาไฟล์ไม่เจอให้ขึ้นเป็นตัวหนังสือแทน

        top_bar_layout.addWidget(self.logo_label)

        top_bar_widget.setMaximumHeight(400)
        main_layout.addWidget(top_bar_widget)

        # --- ส่วนที่เพิ่มเข้ามาใหม่: แผงควบคุมเวลาด้านบนสำหรับทุก Player ---
        time_setting_layout = QHBoxLayout()
        time_setting_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        setting_label = QLabel("ตั้งเวลา (นาที): ")
        setting_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))

        # ตัวเลือกตัวเลข (SpinBox) ป้องกันไม่ให้ผู้ใช้พิมพ์ข้อความผิดพลาด
        self.time_spinbox = QSpinBox()
        self.time_spinbox.setRange(1, 60)       # ตั้งเวลาได้ตั้งแต่ 1 ถึง 60 นาที
        self.time_spinbox.setValue(3)           # ค่าเริ่มต้นคือ 3 นาที
        self.time_spinbox.setFont(QFont("Arial", 16))
        # self.time_spinbox.setFixedSize(120, 60)
        self.time_spinbox.setFixedWidth(120)

        self.time_spinbox.valueChanged.connect(self.sync_players_time)
        top_bar_layout.addWidget(self.time_spinbox)
        time_setting_layout.addWidget(setting_label)
        time_setting_layout.addWidget(self.time_spinbox)

        main_layout.addLayout(time_setting_layout)
        
        # ส่วนที่ 1: แนวนอนสำหรับแสดง Player ทั้ง 3
        players_layout = QHBoxLayout()

        self.players = [] # เก็บ Object ของผู้เล่นไว้เพื่อเรียกใช้ตอน Reset All
        for i in range(1, 4):
            player = PlayerWidget(i, self.time_spinbox.value())
            self.players.append(player)
            players_layout.addWidget(player)

        main_layout.addLayout(players_layout, stretch=1)

        # ส่วนที่ 2: ปุ่ม Reset รวม
        self.btn_global_reset = QPushButton("Reset All Players")
        self.btn_global_reset.setFont(QFont("Arial", 30, QFont.Weight.Bold))
        self.btn_global_reset.setStyleSheet(
            "background-color: #333333; color: white; padding: 10px; border-radius: 5px;"
        )
        self.btn_global_reset.clicked.connect(self.global_reset)
        main_layout.addWidget(self.btn_global_reset)

        self.setLayout(main_layout)

    def global_reset(self):
        # วนลูปสั่งรีเซ็ตทุก Player
        for player in self.players:
            player.reset_timer()

    def distribute_watt_data(self):
        data = self.device.read_serial()
        
        if data is not None:
            try:
                # แปลงข้อมูลเป็นตัวเลข (ป้องกัน error กรณีส่งข้อมูลแปลกๆ มา)
                val = float(data) 
                
                # ส่งค่าให้แต่ละคนที่กด Start อยู่
                for player in self.players:
                    if player.is_playing: 
                        player.eram.append(val)                 # เอาค่าไปเก็บในลิสต์ส่วนตัวของ Player นั้น
                        player.update_watt(sum(player.eram))    # คำนวณผลรวมและอัปเดตหน้าจอ
            
            except ValueError:
                # ถ้าข้อมูลที่ส่งมาไม่ใช่ตัวเลข โปรแกรมจะได้ไม่เด้งปิดตัวเอง
                pass

    def sync_players_time(self):
        new_minutes = self.time_spinbox.value()
        for player in self.players:
            player.change_initial_time(new_minutes)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())