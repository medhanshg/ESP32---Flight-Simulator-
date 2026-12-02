import time; 

replay = [
    "HEARTBEAT,12",
    "SENSOR,FAULT",
    "HEARTBEAT,abc",
    None,
    None,
    "HEARTBEAT,14",
    "SENSOR,OK,24.6",
]

def parse_packet(packet):
    fields = packet.strip().split(",")
    try:
        if len(fields) == 2:
            if fields[0] == "HEARTBEAT":
                sequence = int(fields[1])
                return ("HEARTBEAT", sequence)

            if fields[0] == "SENSOR" and fields[1] == "FAULT":
                return ("SENSOR", "FAULT")

        if len(fields) == 3 and fields[0] == "SENSOR" and fields[1] == "OK":
            reading = float(fields[2])
            return ("SENSOR", "OK", reading)

    except ValueError:
        return None
    return None

def monitor(ticks): 
    last_sequence = None
    last_heartbeat_at = None
    heartbeat_lost = False
    for now, packet in ticks: 

        if packet is not None:
            result = parse_packet(packet)

            if result is None:
                print("INVALID PACKET")
            else:
                if(result[0] == "HEARTBEAT"): 
                    sequence = result[1]; 
                    last_heartbeat_at = now; 

                    if(heartbeat_lost == True): 
                        print("HEARTBEAT OK")
                        heartbeat_lost = False; 

                    if(last_sequence is not None): 
                        expected = last_sequence + 1
                        if(sequence != expected): 
                            print(f"Expected {expected}, received {sequence}")
                    last_sequence = sequence; 
                else: 
                    if(result[1] == "FAULT"):
                        print("Sensor Fault")
                    else: 
                        print("Sensor Reading: " + str(result[2]))

        if last_heartbeat_at is not None and not heartbeat_lost:
            if now - last_heartbeat_at >= 3:
                print("HEARTBEAT LOST")
                heartbeat_lost = True   

def timed_ticks(replay): 
    for packet in replay: 
        yield(time.monotonic(), packet)
        time.sleep(1)

def run_replay(replay): 
    monitor(enumerate(replay))
            
print("Fault and recovery replay")
run_replay(replay)

print("\nNormal replay")
run_replay(["HEARTBEAT,1", "SENSOR,OK,24.6", "HEARTBEAT,2"])

print("\nTwo seconds without a heartbeat")
run_replay(["HEARTBEAT,1", None, None])

print("\nThree seconds without a heartbeat")
run_replay(["HEARTBEAT,1", None, None, None])

print("\nTimed fault and recovery replay")
monitor(timed_ticks(replay))

