#!/bin/bash
sudo tc qdisc del dev lo root 2>/dev/null
sudo tc qdisc add dev lo root netem loss 5% delay 25ms rate 10mbit

declare -a windows=(64 128 256)

for w in "${windows[@]}"; do
    sum=0
    for i in {1..5}; do
        rm -f /tmp/lima/r4_25_$w.jpg
        python3 Receiver4.py 55100 /tmp/lima/r4_25_$w.jpg $w > /dev/null 2>&1 &
        rec_pid=$!
        sleep 0.2
        # sender4 args: localhost port filename timeout(ms) window_size
        out=$(python3 Sender4.py localhost 55100 test.jpg 80 $w 2>/dev/null)
        sum=$(echo "$sum + $out" | bc)
        kill -9 $rec_pid 2>/dev/null
        wait $rec_pid 2>/dev/null
    done
    avg=$(echo "$sum / 5" | bc)
    echo "Window Size $w: $avg KBps"
done
