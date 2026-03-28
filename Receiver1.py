# TODO: replace this comment with your Forename, Surname, and Matriculation Number 

import sys
import socket
import struct

port = int(sys.argv[1])
filename = sys.argv[2]

def main():
    # Create a UDP socket for receiving packets
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # Bind to all interfaces (empty string) on the specified port
    # Assigning a specific local IP address and port number to a network socket, allowing it to receive incoming data on that address
    sock.bind(("", port))

    # Open the target file in binary write mode
    with open(filename, 'wb') as f:
        while True:
            # Receive up to 2048 bytes from the socket
            packet, addr = sock.recvfrom(2048)
            
            # Extract the 3-byte header and the remaining payload data
            header = packet[:3]
            data = packet[3:]
            
            # Unpack the header into sequence number and EOF flag based on the ">H B" structure
            seq_num, eof = struct.unpack(">H B", header)
            
            # Write the payload data to the file if it exists
            if data:
                f.write(data)
                
            # If the EOF flag is set, this was the last packet, so stop listening
            if eof == 1:
                break

    # Close the socket when done receiving the file
    sock.close()

if __name__ == "__main__":
    main()
