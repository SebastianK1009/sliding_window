#!/bin/bash
cd "/Users/sebastian/Edinburgh/Computer Communications & Networks/comn26cw-main-sliding_window/sliding_window"
echo "--- Testing Part 4: Selective Repeat ---"

# Fixed TC parameters per Part 4 specification
delay=25
timeout=80
sudo tc qdisc del dev lo root 2>/dev/null
sudo tc qdisc add dev lo root netem loss 5% delay ${delay}ms rate 10mbit

windows=(1 2 4 8 16 32)
echo "TC Profile: 25ms one-way delay, 5% loss, 10Mbps bandwidth."

for w in "${windows[@]}"; do
    echo "Testing Window Size: $w"
    rm -f "/tmp/lima/rfile4_${w}.jpg"
    
    python3 Receiver4.py 54344 "/tmp/lima/rfile4_${w}.jpg" $w &
    rec_pid=$!
    
    sleep 1
    output=$(python3 Sender4.py localhost 54344 test.jpg $timeout $w)
    
    sleep 1
    kill $rec_pid 2>/dev/null
    
    diff "test.jpg" "/tmp/lima/rfile4_${w}.jpg" >/dev/null
    if [ $? -eq 0 ]; then
        echo -e "Result: SUCCESS | Throughput: ${output} KB/s"
    else
        echo -e "Result: FAILED"
    fi
done
