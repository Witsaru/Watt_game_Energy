import serial
import time

class Raed_serial():

    def __init__(self, PORT = "COM10", BAUDRATE = 115200):
        self.port = PORT
        self.baudrate = BAUDRATE
        self.ser = None

    def read_serial(self):
        # 2. เช็คก่อนว่าเชื่อมต่อสำเร็จและมี self.ser แล้วหรือยัง
        if self.ser is None:
            # ถ้ายังไม่มีให้คืนค่า None กลับไปและไม่ทำคำสั่งถัดไป ป้องกันการ Error
            return None 

        try:
            line = self.ser.readline()
            if line:
                return line.decode('utf-8').rstrip()
        except Exception as e:
            print(f"Read Error: {e}")
        return None
        
    def close_port(self):
        if self.ser is not None:
            self.ser.close()

    def check_serial(self):

        try:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=1)
            time.sleep(2)

        except Exception as e:
            print("Error: {e}")


if __name__ == "__main__":

    my_device = Raed_serial()
    my_device.check_serial()
    
    while True:
        try:
            data = my_device.read_serial()
            if data:
                print(f"Received: {float(data)}")
        except KeyboardInterrupt:
            print("Stopping...")
            my_device.close_port()
            break