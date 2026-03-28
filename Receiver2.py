# TODO: replace this comment with your Forename, Surname, and Matriculation Number 

import sys
import socket
import struct

port = int(sys.argv[1])
filename = sys.argv[2]

def main():
    # Setup the UDP receiver socket on the designated port
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("", port))
    
    # In Stop-and-Wait, we expect packets to arrive sequentially
    expected_seq = 0
    
    with open(filename, 'wb') as f:
        while True:
            # Block until a packet is received
            packet, addr = sock.recvfrom(2048)
            
            # Unpack the 3-byte layout (2-byte SeqNum, 1-byte EOF flag)
            header = packet[:3]
            data = packet[3:]
            
            seq_num, eof = struct.unpack(">H B", header)
            
            # If the sequence number is exactly what we expected (in-order delivery)
            if seq_num == expected_seq:
                if data:
                    f.write(data) # Only save the data internally here
                
                # Send the expected ACK packet back to the sender
                ack_packet = struct.pack(">H", seq_num)
                sock.sendto(ack_packet, addr)
                
                # Increment sequence number for the next required packet 
                expected_seq = (expected_seq + 1) % 65536
                
                if eof == 1:
                    break
            else:
                # If sequence number doesn't match, this is an out-of-order or duplicate packet.
                # Must resend ACK for the received sequence so the sender knows what hit the receiver.
                ack_packet = struct.pack(">H", seq_num)
                sock.sendto(ack_packet, addr)

    # Clean up the port assignment once EOF is fully read and ACK'ed
    sock.close()

if __name__ == "__main__":
    main()

