from serial.tools import list_ports

VENDOR_ID = 0x33C3
PRODUCT_ID = 0x7792


def find_device():
    for port in list_ports.comports():
        if port.vid == VENDOR_ID and port.pid == PRODUCT_ID:
            return port

    return None
