cd "/Users/sebastian/Edinburgh/Computer Communications & Networks/comn26cw-main-sliding_window/sliding_window"
sudo tc qdisc del dev lo root 2>/dev/null
sudo tc qdisc add dev lo root netem loss 5% delay 25ms rate 10mbit

for w in 1 2 4 8 16 32 64; do
    echo "--- Window size: $w ---"
    rm -f /tmp/lima/rfile4_${w}.jpg
    python3 Receiver4.py 54347 /tmp/lima/rfile4_${w}.jpg $w &
    REC_PID=$!
    sleep 1
    
    python3 Sender4.py localhost 54347 test.jpg 80 $w
    
    kill $REC_PID 2>/dev/null
    sleep 1
    
    diff test.jpg /tmp/lima/rfile4_${w}.jpg >/dev/null && echo "SUCCESS" || echo "FAIL"
done
