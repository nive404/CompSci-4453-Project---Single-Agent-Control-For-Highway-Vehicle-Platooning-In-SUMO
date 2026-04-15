import gymnasium as gym
from gymnasium import spaces
import numpy as np
import traci


class PlatoonEnv(gym.Env):
    
    def __init__(self):
        
        super(PlatoonEnv, self).__init__()
        
        self.sumo_cmd = ["sumo", "-c", "sumo_env/config.sumocfg"]
        
        self.observation_space = spaces.Box(
            low=np.array([0,0,-30]),
            high=np.array([100,30,30]),
            dtype=np.float32
        )
        
        self.action_space = spaces.Box(
            low=np.array([-3]),
            high=np.array([3]),
            dtype=np.float32
        )
        
        self.target_gap = 15
    
    def reset(self, seed=None):
        
        if traci.isLoaded():
            traci.close()
        traci.start(self.sumo_cmd)
        
        self.step_count = 0
        
        traci.simulationStep()
        
        if "sumo-gui" in self.sumo_cmd[0]:
            traci.gui.trackVehicle("View #0", "veh1")
        
        return self._get_state(), {}
    
    def step(self, action):
        #accel = action[0]
        vehicles = traci.vehicle.getIDList()
        #disable sumo control for leader
        if "veh0" in vehicles:
            if self.step_count < 150:
                traci.vehicle.setSpeed("veh0", 20)
            elif 150 <= self.step_count <= 200:
                leader_speed = traci.vehicle.getSpeed("veh0")
                new_speed = max(leader_speed - 0.3, 5)
                traci.vehicle.setSpeed("veh0", new_speed)
            else:
                traci.vehicle.setSpeed("veh0", 5)
            #RL control for the follower vehcile
        if "veh1" in vehicles:
            traci.vehicle.setSpeedMode("veh1", 0)
            speed = traci.vehicle.getSpeed("veh1")
            accel = np.clip(action[0], -2, 2)
            new_speed = np.clip(speed + accel * 0.3, 0, 30)
            traci.vehicle.setSpeed("veh1", new_speed)
        traci.simulationStep()
            
        state = self._get_state()
        reward = self._compute_reward(state)
        gap = state[0]
        self.step_count +=1
        #done = self.step_count > 300
        if gap < 2:
            done = True
        else:
            done = (self.step_count > 300)
        return state, reward, done, False, {}
    
    def _get_state(self):
        vehicles = traci.vehicle.getIDList()
        if "veh1" in vehicles and "veh0" in vehicles:
            leader = traci.vehicle.getLeader("veh1")
            
            if leader:
                gap = leader[1]
            else:
                gap = 100
            
            speed = traci.vehicle.getSpeed("veh1")
            
            leader_speed = traci.vehicle.getSpeed("veh0")
            
            relative_speed = leader_speed - speed
        
        else:
            
            gap = 100
            speed = 0
            relative_speed = 0
        
        return np.array([gap, speed, relative_speed], dtype=np.float32)
    
    def _compute_reward(self, state):
        
        gap, speed, relative_speed = state
        
        gap = min(gap, 50)
        gap_error = abs(gap - self.target_gap)
        
        reward = 1 - 0.05 * gap_error - 0.05 * abs(relative_speed)
        if gap < 2:
            return -100
        
        return reward
    
    def close(self):
        traci.close()