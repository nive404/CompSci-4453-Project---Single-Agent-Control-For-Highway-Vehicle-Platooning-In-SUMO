import traci 
from stable_baselines3 import PPO
from env import PlatoonEnv

model = PPO.load("platoon_rl")

env = PlatoonEnv()
env.sumo_cmd = ["sumo-gui", "-c", "sumo_env/config.sumocfg"]

obs, _ = env.reset()

for step in range(300):
    
    action, _ = model.predict(obs)
    
    obs, reward, done, _, _ = env.step(action)
    
    if done:
        break
    
env.close()
