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
            packets.append((header + chunk, seq_num % 65536))
            
            if eof == 1:
                break
            seq_num += 1

    total_packets = len(packets)
    base = 0
    next_seqnum = 0
    
    start_time = time.time()
    timer_start = 0
    retries = 0
    
    while base < total_packets:
        while next_seqnum < base + windowSize and next_seqnum < total_packets:
            sock.sendto(packets[next_seqnum][0], (remoteHost, port))
            if base == next_seqnum:
                timer_start = time.time()
            next_seqnum += 1
            
        if base < next_seqnum:
            time_to_wait = timeout_secs - (time.time() - timer_start)
            if time_to_wait <= 0:
                next_seqnum = base
                retries += 1
                if retries > 20: 
                    break
                continue
            timeout = time_to_wait
        else:
            timeout = timeout_secs
            
        ready = select.select([sock], [], [], timeout)
        
        if ready[0]:
            try:
                while True:
                    ack_packet, _ = sock.recvfrom(2048)
                    ack_seq = struct.unpack(">H", ack_packet[:2])[0]
                    
                    base_seq = packets[base][1]
                    distance = (ack_seq - base_seq) % 65536
                    
                    if distance < (next_seqnum - base):
                        base += (distance + 1)
                        timer_start = time.time()
                        retries = 0
            except (BlockingIOError, socket.error):
                pass
        else:
            next_seqnum = base
            retries += 1
            if retries > 20:
                break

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

