import traci    
import numpy
import matplotlib.pyplot as plt
from stable_baselines3 import PPO
from env import PlatoonEnv

model = PPO.load("platoon_rl")

env = PlatoonEnv()
env.sumo_cmd = ["sumo", "-c", "sumo_env/config.sumocfg"]
obs, _ = env.reset()
traci.simulationStep()

gap_log = []
leader_speed_log = []
follower_speed_log = []
time_log = []

for step in range(300):
    action, _ = model.predict(obs)
    obs, reward, done, _, _ = env.step(action)
    
    vehicles = traci.vehicle.getIDList()
    
    if "veh1" in vehicles:
        leader = traci.vehicle.getLeader("veh1")
        
        if leader:
            leader_id, gap = leader
        else:
            gap = 50

        follower_speed = traci.vehicle.getSpeed("veh1")
        leader_speed = traci.vehicle.getSpeed("veh0")

        gap_log.append(gap)
        leader_speed_log.append(leader_speed)
        follower_speed_log.append(follower_speed)
        time_log.append(step)
        
    #if done:
    #    break

env.close()

# Plot 1: Gap vs Time

plt.figure()
plt.plot(time_log, gap_log)
plt.axhline(y=15, linestyle="--", label="target gap") 
plt.axvline(x=150, linestyle="--", color="pink", label="disturbance")  # target gap
plt.xlabel("Time (s)")
plt.ylabel("Gap (m)")
plt.title("Platoon Gap vs Time")
plt.legend()
plt.savefig("gap_vs_time.png")

#Plot 2: Speed vs Time

plt.figure()
plt.plot(time_log, leader_speed_log, label="Leader")
plt.plot(time_log, follower_speed_log, label="Follower")
plt.axvline(x=150, linestyle="--", color="pink", label="disturbance")
plt.xlabel("Time (s)")
plt.ylabel("Speed (m/s)")
plt.title("Vehicle Speed vs Time")
plt.legend()
plt.savefig("speed_vs_time.png")

plt.show()

