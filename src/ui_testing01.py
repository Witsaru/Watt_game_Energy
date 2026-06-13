import sys
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, 
                               QHBoxLayout, QLabel, QPushButton, QFrame)
from PySide6.QtCore import QTimer, Qt

class PlayerPanel(QFrame):
    def __init__(self, player_id):
        super().__init__()
        # ตั้งค่ากรอบให้ดูมีมิติแยกแต่ละ Player
        self.setFrameStyle(QFrame.Panel | QFrame.Raised)
        self.setLineWidth(2)
        
        self.player_id = player_id
        self.time_left = 180  # 3 นาที = 180 วินาที
        self.watt_value = 0.0

        # --- สร้าง UI Components ---
        self.title_label = QLabel(f"Player {self.player_id}")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("font-size: 20px; font-weight: bold;")

        self.watt_label = QLabel(f"{self.watt_value:.1f} W")
        self.watt_label.setAlignment(Qt.AlignCenter)
        self.watt_label.setStyleSheet("font-size: 28px; color: #2980b9; font-weight: bold; margin: 10px 0;")

        self.timer_label = QLabel("03:00")
        self.timer_label.setAlignment(Qt.AlignCenter)
        self.timer_label.setStyleSheet("font-size: 32px; color: #e74c3c; font-weight: bold;")

        self.start_btn = QPushButton("Start (3 Min)")
        self.start_btn.setMinimumHeight(40)
        self.start_btn.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.start_btn.clicked.connect(self.start_timer)

        # --- จัดวาง Layout ---
        layout = QVBoxLayout()
        layout.addWidget(self.title_label)
        layout.addWidget(self.watt_label)
        layout.addWidget(self.timer_label)
        layout.addWidget(self.start_btn)
        self.setLayout(layout)

        # --- ตั้งค่า Timer สำหรับนับถอยหลัง ---
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)

    def start_timer(self):
        # รีเซ็ตเวลาและเริ่มนับ
        self.time_left = 180
        self.update_display()
        self.start_btn.setEnabled(False) # ปิดปุ่มชั่วคราวขณะนับเวลา
        self.start_btn.setText("Running...")
        self.timer.start(1000) # ทำงานทุกๆ 1000 ms (1 วินาที)

    def update_timer(self):
        if self.time_left > 0:
            self.time_left -= 1
            self.update_display()
        else:
            # หมดเวลา
            self.timer.stop()
            self.start_btn.setEnabled(True)
            self.start_btn.setText("Restart")

    def update_display(self):
        # คำนวณนาทีและวินาทีเพื่อแสดงผล
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        self.timer_label.setText(f"{minutes:02d}:{seconds:02d}")

    def update_watt(self, new_watt):
        # ฟังก์ชันสำหรับอัปเดตค่าวัตต์จากระบบภายนอก (เช่น จากบอร์ดไมโครคอนโทรลเลอร์)
        self.watt_value = new_watt
        self.watt_label.setText(f"{self.watt_value:.1f} W")


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Watt & Timer Monitor - 3 Players")
        self.resize(700, 300)

        main_layout = QHBoxLayout()

        # สร้าง Player Panel จำนวน 3 ชุด
        self.players = []
        for i in range(1, 4):
            player_panel = PlayerPanel(i)
            self.players.append(player_panel)
            main_layout.addWidget(player_panel)

        self.setLayout(main_layout)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())