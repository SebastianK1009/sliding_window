# TODO: replace this comment with your Forename, Surname, and Matriculation Number 

import sys
import socket
import struct

port = int(sys.argv[1])
filename = sys.argv[2]
windowSize = int(sys.argv[3])

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("", port))
    
    rcv_base = 0
    buffer = {}
    
    with open(filename, 'wb') as f:
        while True:
            packet, addr = sock.recvfrom(2048)
            
            header = packet[:3]
            data = packet[3:]
            
            seq_num, eof = struct.unpack(">H B", header)
            
            distance = (seq_num - rcv_base) % 65536
            
            if distance < windowSize:
                ack_packet = struct.pack(">H", seq_num)
                sock.sendto(ack_packet, addr)
                
                if seq_num not in buffer:
                    buffer[seq_num] = (data, eof)
                
                while rcv_base in buffer:
                    b_data, b_eof = buffer.pop(rcv_base)
                    
                    if b_data:
                        f.write(b_data)
                        
                    rcv_base = (rcv_base + 1) % 65536
                    
                    if b_eof == 1:
                        sock.close()
                        return
            elif distance >= (65536 - windowSize):
                ack_packet = struct.pack(">H", seq_num)
                sock.sendto(ack_packet, addr)

if __name__ == "__main__":
    main()

