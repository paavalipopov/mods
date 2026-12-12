"""Sends console commands to a running server over RCON.

Usage, from Minecraft/IndustrialRecrafted: python3 ../Tools/rcon.py '<command>' ['sleep <seconds>'] ...
Reads rcon.port and rcon.password from run/server.properties (or the file in RCON_PROPERTIES),
where enable-rcon must be true. Prints each command's reply.
"""
import os
import socket
import struct
import sys
import time


def read_properties(path):
    props = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, value = line.rstrip("\n").split("=", 1)
                props[key] = value
    return props


def packet(request_id, kind, body):
    payload = body.encode("utf-8") + b"\x00\x00"
    return struct.pack("<iii", len(payload) + 8, request_id, kind) + payload


def receive(sock):
    length = struct.unpack("<i", sock.recv(4))[0]
    data = b""
    while len(data) < length:
        data += sock.recv(length - len(data))
    request_id = struct.unpack("<i", data[:4])[0]
    return request_id, data[8:-2].decode("utf-8")


def main():
    props = read_properties(os.environ.get("RCON_PROPERTIES", "run/server.properties"))
    if props.get("enable-rcon") != "true" or not props.get("rcon.password"):
        sys.exit("Set enable-rcon=true and rcon.password in server.properties first")
    sock = socket.create_connection(("127.0.0.1", int(props.get("rcon.port", "25575"))), timeout=30)
    # Type 3 logs in; the server answers with request id -1 for a wrong password
    sock.send(packet(1, 3, props["rcon.password"]))
    if receive(sock)[0] == -1:
        sys.exit("RCON refused the password")
    for command in sys.argv[1:]:
        if command.startswith("sleep "):
            time.sleep(float(command.split()[1]))
            continue
        # Type 2 runs a command
        sock.send(packet(2, 2, command))
        print(f"> {command}\n  {receive(sock)[1]}")


if __name__ == "__main__":
    main()
