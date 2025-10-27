#!/usr/bin/env python3
import serial, time, argparse

# === Feetech STS3215 protocol constants ===
WRITE = 0x03
ADDR_MODE = 0x1D
ADDR_POSITION = 0x2A

def checksum(data): return (~sum(data) & 0xFF)

def send_packet(ser, sid, instruction, params):
    """Build and send packet"""
    packet = bytearray([0xFF, 0xFF, sid, len(params) + 2, instruction])
    packet += bytearray(params)
    packet.append(checksum(packet[2:]))
    ser.write(packet)
    time.sleep(0.02)

def set_mode(ser, sid, mode):
    send_packet(ser, sid, WRITE, [ADDR_MODE, mode])
    print(f"Set mode {mode}")

def move_to(ser, sid, degrees):
    """Move servo to a given angle (0–360° ≈ 0–4095 units)"""
    pos = int(degrees / 360 * 4095)
    send_packet(ser, sid, WRITE, [ADDR_POSITION, pos & 0xFF, pos >> 8])
    print(f"→ Move {degrees:.1f}° ({pos})")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default="/dev/ttyACM0")
    parser.add_argument("--id", type=int, default=1)
    parser.add_argument("--baud", type=int, default=1_000_000)
    args = parser.parse_args()

    with serial.Serial(args.port, args.baud, timeout=0.1) as ser:
        print(f"Opened {args.port} at {args.baud} bps")
        set_mode(ser, args.id, 0)   # 0 = position mode
        for angle in [180, 90, 270]:
            move_to(ser, args.id, angle)
            time.sleep(1)

if __name__ == "__main__":
    main()

