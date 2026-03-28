# TODO: replace this comment with your Forename, Surname, and Matriculation Number 

import sys
import socket
import struct
import time
import os
import select

remoteHost = sys.argv[1]
port = int(sys.argv[2])
filename = sys.argv[3]
retryTimeout = int(sys.argv[4])
windowSize = int(sys.argv[5])

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setblocking(False)
    
    timeout_secs = retryTimeout / 1000.0
    
    packets = []
    seq_num = 0
    with open(filename, 'rb') as f:
        while True:
            chunk = f.read(1024)
            eof = 1 if len(chunk) < 1024 else 0
            
            header = struct.pack(">H B", seq_num % 65536, eof)
            packets.append({"data": header + chunk, "seq": seq_num % 65536, "acked": False, "send_time": 0, "sent": False})
            
            if eof == 1:
                break
            seq_num += 1

    total_packets = len(packets)
    base = 0
    next_seqnum = 0
    
    start_time = time.time()
    eof_retries = 0
    
    while base < total_packets:
        while next_seqnum < base + windowSize and next_seqnum < total_packets:
            sock.sendto(packets[next_seqnum]["data"], (remoteHost, port))
            packets[next_seqnum]["send_time"] = time.time()
            packets[next_seqnum]["sent"] = True
            next_seqnum += 1
            
        current_time = time.time()
        timeout_to_wait = timeout_secs
        
        for i in range(base, next_seqnum):
            if not packets[i]["acked"] and packets[i]["sent"]:
                elapsed = current_time - packets[i]["send_time"]
                if elapsed >= timeout_secs:
                    sock.sendto(packets[i]["data"], (remoteHost, port))
                    packets[i]["send_time"] = current_time
                    if base == total_packets - 1:
                        eof_retries += 1
                else:
                    remaining = timeout_secs - elapsed
                    if remaining < timeout_to_wait:
                        timeout_to_wait = remaining
                        
        if eof_retries > 20:
            break
            
        timeout_to_wait = max(0.001, timeout_to_wait)
                        
        ready = select.select([sock], [], [], timeout_to_wait)
        
        if ready[0]:
            try:
                while True:
                    ack_packet, _ = sock.recvfrom(2048)
                    ack_seq = struct.unpack(">H", ack_packet[:2])[0]
                    
                    base_seq_mod = packets[base]["seq"]
                    distance = (ack_seq - base_seq_mod) % 65536
                    
                    if distance < windowSize:
                        ack_idx = base + distance
                        if ack_idx < total_packets:
                            packets[ack_idx]["acked"] = True
                            
                            while base < total_packets and packets[base]["acked"]:
                                base += 1
                                eof_retries = 0
                    elif distance >= (65536 - windowSize):
                        pass
                                
            except (BlockingIOError, socket.error):
                pass

    end_time = time.time()
    sock.close()
    
    transfer_time = end_time - start_time
    if transfer_time <= 0:
        transfer_time = 0.0001
        
    file_size_kb = os.path.getsize(filename) / 1024.0
    throughput = file_size_kb / transfer_time
    
    print(int(round(throughput)))

if __name__ == "__main__":
    main()

