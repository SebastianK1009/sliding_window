## Plan: Implement COMN Sliding Window Coursework

This plan outlines the implementation of four distinct UDP file-transfer programs inside a coursework VM, utilizing Linux TC for link emulation.

**Steps**

### Phase 1: Basic UDP Transfer (Ideal Conditions)
1. **Receiver1**: Create a UDP socket bound to `Port`. Loop indefinitely reading 1027-byte packets. Unpack header (SeqNum, EOF) and write payload to `<Filename>`. If EOF is 1, close the file and socket, then exit.
2. **Sender1**: Open file in binary mode. Read chunks of 1024 bytes. Construct header using `struct.pack(">H B", seq_num, eof_flag)`. Prepend to payload. Send via `socket.sendto()` to `RemoteHost:Port`. Loop until file ends.

### Phase 2: Stop-and-Wait (rdt3.0)
1. **Receiver2**: Extend `Receiver1.py` to send a 2-byte ACK `struct.pack(">H", seq_num)` back to the sender port for every correctly received packet. Deduplicate packets by checking `seq_num` against the last highest sequential packet received.
2. **Sender2**: Extend `Sender1.py`. Implement blocking `socket.settimeout(RetryTimeout/1000)`. After sending, loop reading socket until the expected ACK is received. If timeout occurs, resend the current packet. Track start/end time and calculate average throughput ($KB/s$). Print `[retransmissions] [throughput]`.

### Phase 3: Go-Back-N (GBN)
1. **Receiver3**: 
   - Accept in-order packets matching `expected_seq`. Write to file, increment `expected_seq`, and send cumulative `ACK(expected_seq - 1)`. 
   - If out-of-order, discard data and send duplicate `ACK(expected_seq - 1)`.
2. **Sender3**: 
   - Introduce `WindowSize` using `select.select()` for non-blocking I/O. Maintain `base` and `next_seqnum` limits.
   - Buffer in-flight `[base, ..., next_seqnum-1]` packets.
   - If timer exceeds `RetryTimeout`, resend all packets in the window from `base` to `next_seqnum - 1`. If an ACK arrives, update `base = ack + 1` and reset timer.
   - Print `[throughput]`.

### Phase 4: Selective Repeat (SR)
1. **Receiver4**: Add `WindowSize`. Buffer out-of-order packets locally.
   - Set interval `[rcv_base, rcv_base + N - 1]`.
   - If `seq == rcv_base`, contiguous buffered packets are written to file and `rcv_base` advances forward. Send immediate `ACK(seq)`.
   - For duplicates outside this range, resend `ACK(seq)`.
2. **Sender4**: 
   - Track per-packet independent timers mapped in a dictionary.
   - Continuously poll timeouts; resend *only* the specific expired packets without impacting the base. 
   - If ACK matches `base`, march `base` sequence index forward sequentially. Unload and print `[throughput]`.

**Relevant files**
- `Sender1.py` - Standard sender. Uses `struct.pack` for header formulation.
- `Receiver1.py` - Standard receiver loop. Uses `struct.unpack` and discards headers.
- `Sender2.py` / `Receiver2.py` - Implement `socket.settimeout()` mechanisms.
- `Sender3.py` / `Receiver3.py` - Introduces `select.select()` handling bounds for Cumulative ACKs.
- `Sender4.py` / `Receiver4.py` - Uses dictionaries mapping `sequence_number` to individual packet timestamps (Timers) enabling SR logic.

**Verification**
1. Test Part 1: No TC rules (`sudo tc qdisc del dev lo root`). Execute scripts, diff `sfile rfile`.
2. Test Part 2: Emulate packet loss (`sudo tc qdisc add dev lo ... loss 5% delay 5ms rate 10mbit`). `python3 Sender2.py`. Inspect terminal output format strictly.
3. Test Parts 3 & 4: Ensure varying `WindowSize` outputs valid throughput. Utilize `tcpdump -i lo -n udp` to inspect real-time frame sizes overhead.

**Decisions**
- `struct` enforces exact byte limitations for cross-platform headers reliably without 3rd party components.
- Concurrency handled using `select.select()` mapping sockets rather than threading per typical C/Python networking curricula.
- Sequence numbers will safely wrap using modulo ($seq\_num = (seq\_num + 1) \% 65536$) so files vastly larger than $65$MB will function continuously.
- Transmission of the final EOF packet assumes retry thresholds instead of infinite stalling if final remote ACK bounds are severed. Ensure termination gracefully after up to 10 retry timeouts.
