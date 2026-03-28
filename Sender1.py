# TODO: replace this comment with your Forename, Surname, and Matriculation Number 

import sys
import socket
import struct

remoteHost = sys.argv[1]
port = int(sys.argv[2])
filename = sys.argv[3]

def main():
    # Create a UDP socket for sending packets
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    seq_num = 0

    # Open the file in binary read mode
    with open(filename, 'rb') as f:
        while True:
            # Read up to 1024 bytes of data per chunk
            chunk = f.read(1024)
            # If the chunk is less than 1024 bytes, it's the last chunk (EOF)
            eof = 1 if len(chunk) < 1024 else 0
            
            # Pack the header: ">H B" means Big-Endian, Unsigned Short (2 bytes), Unsigned Char (1 byte)
            # Total header size is 3 bytes (Sequence Number + EOF flag)
            header = struct.pack(">H B", seq_num, eof)
            packet = header + chunk
            
            # Send the encoded packet over UDP to the receiver
            sock.sendto(packet, (remoteHost, port))
            
            # Stop transmitting if we just sent the End of File chunk
            if eof == 1:
                break
                
            # Increment sequence number and wrap around at 65536
            seq_num = (seq_num + 1) % 65536

    # Close the socket when transmission is complete
    sock.close()

if __name__ == "__main__":
    main()

