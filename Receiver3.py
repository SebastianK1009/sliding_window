# TODO: replace this comment with your Forename, Surname, and Matriculation Number 

import sys
import socket
import struct

port = int(sys.argv[1])
filename = sys.argv[2]

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("", port))
    
    expected_seq = 0
    
    with open(filename, 'wb') as f:
        while True:
            packet, addr = sock.recvfrom(2048)
            
            header = packet[:3]
            data = packet[3:]
            
            seq_num, eof = struct.unpack(">H B", header)
            
            if seq_num == expected_seq:
                if data:
                    f.write(data)
                
                ack_packet = struct.pack(">H", expected_seq)
                sock.sendto(ack_packet, addr)
                
                expected_seq = (expected_seq + 1) % 65536
                
                if eof == 1:
                    break
            else:
                ack_seq = (expected_seq - 1) % 65536
                ack_packet = struct.pack(">H", ack_seq)
                sock.sendto(ack_packet, addr)

    sock.close()

if __name__ == "__main__":
    main()
