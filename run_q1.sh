#!/bin/bash
cd "/Users/sebastian/Edinburgh/Computer Communications & Networks/comn26cw-main-sliding_window/sliding_window"
sudo tc qdisc del dev lo root 2>/dev/null
sudo tc qdisc add dev lo root netem loss 5% delay 5ms rate 10mbit

echo "Retransmission timeout (ms) | Avg Retransmissions | Avg Throughput (KB/s)"
echo "------------------------------------------------------------------------"

timeouts=(5 10 15 20 25 30 40 50 75 100)

for to in "${timeouts[@]}"; do
    total_retrans=0
    total_through=0
    
    for run in {1..5}; do
        rm -f "/tmp/lima/rfile_q1.jpg"
        python3 Receiver2.py 55000 "/tmp/lima/rfile_q1.jpg" &
        rec_pid=$!
        sleep 0.5
        
        output=$(python3 Sender2.py localhost 55000 test.jpg $to)
        
        retrans=$(echo "$output" | awk '{print $1}')
        through=$(echo "$output" | awk '{print $2}')
        
        total_retrans=$((total_retrans + retrans))
        total_through=$((total_through + through))
        
        kill $rec_pid 2>/dev/null
    done
    
    avg_retrans=$((total_retrans / 5))
    avg_through=$((total_through / 5))
    
    printf "%-27s | %-19s | %-20s\n" "$to" "$avg_retrans" "$avg_through"
done
