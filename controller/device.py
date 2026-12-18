"""Detecção USB e abertura exclusiva da porta HONGTAI."""
import errno

VENDOR_ID = 0x33C3
PRODUCT_ID = 0x7792


def matching_ports():
    from serial.tools import list_ports

    return [p for p in list_ports.comports()
            if (p.vid, p.pid) == (VENDOR_ID, PRODUCT_ID)]


def find_device():
    return next(iter(matching_ports()), None)


def select_device(ports):
    if len(ports) != 1:
        raise ValueError(f"Esperava uma tela 33c3:7792. Encontrei {len(ports)}. Confira a captura da VM.")
    return ports[0].device


def open_panel():
    import serial

    path = select_device(matching_ports())
    print("Porta:", path)
    try:
        return serial.Serial(path, 2000000, timeout=.2, write_timeout=2, exclusive=True)
    except OSError as exc:
        if exc.errno == errno.EACCES or "Permission denied" in str(exc):
            raise PermissionError(
                f"Sem acesso a {path}. Consulte a seção Acesso USB no README "
                "e instale a regra 70-noru-lcd.rules."
            ) from exc
        raise
