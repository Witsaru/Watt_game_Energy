import sys
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QGroupBox)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont

class PlayerWidget(QGroupBox):
    """
    คลาสสำหรับสร้าง UI ของแต่ละ Player (เพื่อให้โค้ดนำไปใช้ซ้ำได้ง่าย)
    """
    def __init__(self, player_id):
        super().__init__(f"Player {player_id}")
        self.time_left = 180  # ตั้งเวลาไว้ที่ 180 วินาที (3 นาที)
        self.watt_value = 0   # ค่าเริ่มต้นของ Watt
        
        # ตัวจัดการเวลา (QTimer)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)
        
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()

        # 1. ป้ายแสดงค่า Watt
        self.watt_label = QLabel(f"Watt: {self.watt_value} W")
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

    def stop_timer(self):
        self.timer.stop()

    def reset_timer(self):
        self.timer.stop()
        self.time_left = 180 # กลับไปที่ 3 นาที
        self.update_display()

    def update_timer(self):
        if self.time_left > 0:
            self.time_left -= 1
            self.update_display()
        else:
            self.timer.stop()

    def update_display(self):
        # คำนวณนาทีและวินาที
        mins, secs = divmod(self.time_left, 60)
        self.timer_label.setText(f"{mins:02d}:{secs:02d}")

    # ฟังก์ชันสำหรับอัปเดตค่า Watt จากโปรแกรมหลัก (สามารถเรียกใช้ภายหลังได้)
    def update_watt(self, value):
        self.watt_value = value
        self.watt_label.setText(f"Watt: {self.watt_value} W")


class MainWindow(QWidget):
    """
    หน้าต่างหลักของโปรแกรม ที่รวบรวม Player ทั้ง 3 คน และปุ่ม Global Reset
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3 Players Watt & Timer Monitor")
        self.resize(700, 250)
        self.initUI()

    def initUI(self):
        main_layout = QVBoxLayout()

        # ส่วนที่ 1: แนวนอนสำหรับแสดง Player ทั้ง 3
        players_layout = QHBoxLayout()
        
        self.players = [] # เก็บ Object ของผู้เล่นไว้เพื่อเรียกใช้ตอน Reset All
        for i in range(1, 4):
            player = PlayerWidget(i)
            self.players.append(player)
            players_layout.addWidget(player)

        main_layout.addLayout(players_layout)

        # ส่วนที่ 2: ปุ่ม Reset รวม
        self.btn_global_reset = QPushButton("Reset All Players")
        self.btn_global_reset.setFont(QFont("Arial", 12, QFont.Weight.Bold))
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

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())