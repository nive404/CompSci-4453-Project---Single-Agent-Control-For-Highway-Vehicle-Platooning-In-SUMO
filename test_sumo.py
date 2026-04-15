import traci 
sumoCmd = ["sumo-gui", "-c", "sumo_env/config.sumocfg"]

traci.start(sumoCmd)

step = 0
target_gap = 15

while step < 1000:
    traci.simulationStep()
    
    vehicles = traci.vehicle.getIDList()
    
    if "veh1" in vehicles and "veh0" in vehicles:
        #disabling SUMO automatic control
        traci.vehicle.setSpeedMode("veh1", 0)
        
        leader = traci.vehicle.getLeader("veh1")
        if leader:
            gap = leader[1]
        else:
            gap = 100
        speed = traci.vehicle.getSpeed("veh1")
        
        leader_speed = traci.vehicle.getSpeed("veh0")
        
        relative_speed = leader_speed - speed
        
        state = [gap, speed, relative_speed]
        
        #reward calc
        gap_error = abs(gap - target_gap)
        
        reward = -gap_error - 0.1 * abs(relative_speed)
        
        print("state: ", state, "reward", reward)
        
        
        #simple platoon controller
        #target_gap = 15
        
        if gap < target_gap:
            traci.vehicle.setSpeed("veh1", max(speed - 2, 0))
        else:
            traci.vehicle.setSpeed("veh1", speed+1)
                    
        #   print("gap:", gap, "speed:", speed)
    
    step+= 1
traci.close()