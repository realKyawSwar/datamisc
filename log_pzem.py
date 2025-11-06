import serial
import modbus_tk.defines as cst
from modbus_tk import modbus_rtu
import time
import csv
from datetime import datetime

# Connect to the sensor
sensor = serial.Serial(
    port="COM13",
    baudrate=9600,
    bytesize=8,
    parity='N',
    stopbits=1,
    xonxoff=0
)


def read_current(address=1):
    master = modbus_rtu.RtuMaster(sensor)
    master.set_timeout(2.0)
    master.set_verbose(False)

    try:
        data = master.execute(address, cst.READ_INPUT_REGISTERS, 0, 10)
        current = (data[1] + (data[2] << 16)) / 1000.0  # [A]
        return current
    except Exception as e:
        print(f"Error reading current: {e}")
        return None
    finally:
        master.close()


def log_current_to_csv(duration_minutes=20, interval_seconds=0.3, address=1,
                       filename="current_log.csv"):
    end_time = time.time() + duration_minutes * 60

    with open(filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Timestamp", "Current (A)"])

        while time.time() < end_time:
            current = read_current(address)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if current is not None:
                writer.writerow([timestamp, current])
                print(f"{timestamp} - Current: {current:.3f} A")
            else:
                writer.writerow([timestamp, "Error"])

            time.sleep(interval_seconds)

    if sensor.is_open:
        sensor.close()


if __name__ == '__main__':
    log_current_to_csv()
