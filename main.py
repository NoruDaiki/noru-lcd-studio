import argparse
from controller.device import find_device


def main():
    parser = argparse.ArgumentParser(
        description="Noru LCD Studio"
    )

    parser.add_argument("command", choices=["info"])
    args = parser.parse_args()

    if args.command == "info":
        device = find_device()

        if device is None:
            print("Tela LCD não encontrada.")
            return

        print("Tela LCD encontrada!")
        print(f"Porta: {device.device}")
        print(f"Fabricante: {device.manufacturer}")
        print(f"Produto: {device.product}")
        print(f"VID: {device.vid:04x}")
        print(f"PID: {device.pid:04x}")


if __name__ == "__main__":
    main()
