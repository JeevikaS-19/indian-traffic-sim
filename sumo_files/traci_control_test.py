import os
import sys
import traci

if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("Please set the SUMO_HOME environment variable")

sumo_cmd = ["sumo-gui", "-c", "simple.sumocfg"]
traci.start(sumo_cmd)

target_vid = None
step = 0

while step < 300:
    traci.simulationStep()

    vehicle_ids = traci.vehicle.getIDList()

    # Lock onto the first vehicle we see and stick with it
    if target_vid is None and vehicle_ids:
        target_vid = vehicle_ids[0]
        print(f"Tracking vehicle: {target_vid}")

    if target_vid and target_vid in vehicle_ids:
        speed = traci.vehicle.getSpeed(target_vid)

        # After 50 steps, force this vehicle to slow down hard
        if step == 50:
            print(f"Step {step}: forcing {target_vid} to slow to 3 m/s")
            traci.vehicle.setSpeed(target_vid, 3.0)

        # After 100 steps, force it back to normal (let SUMO decide speed again)
        if step == 100:
            print(f"Step {step}: releasing manual speed control on {target_vid}")
            traci.vehicle.setSpeed(target_vid, -1)  # -1 hands control back to SUMO

        # After 150 steps, force a lane change to lane 0
        if step == 150:
            print(f"Step {step}: forcing {target_vid} to change to lane 0")
            traci.vehicle.changeLane(target_vid, 0, 5.0)  # lane index 0, hold for 5 seconds

        if step % 20 == 0:
            print(f"Step {step} | {target_vid} | Speed: {speed:.2f} m/s | Lane: {traci.vehicle.getLaneID(target_vid)}")

    step += 1

traci.close()
print("Done.")