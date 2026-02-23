import yaml
import os
from stable_baselines3 import PPO, DQN
from stable_baselines3.common.env_util import make_vec_env
from engine.rl_env import TradingEnv
from engine.exchange import create_exchange
from engine.data import fetch_ohlcv
from engine.indicators import add_indicators

def load_config():
    with open("config.yaml") as f:
        return yaml.safe_load(f)

def train():
    config = load_config()
    
    # Fetch Data for Environment
    exchange = create_exchange(config)
    print("Fetching data...")
    df = fetch_ohlcv(exchange, config["trading"]["symbol"], config["trading"]["timeframe"], limit=2000)
    df = add_indicators(df, config)
    df = df.dropna()
    
    # Create Environment
    env = TradingEnv(df)
    
    # Initialize Model
    model_type = config["rl"]["model_type"]
    if model_type == "PPO":
        model = PPO("MlpPolicy", env, verbose=1, 
                    learning_rate=config["rl"]["learning_rate"],
                    gamma=config["rl"]["gamma"],
                    ent_coef=config["rl"]["ent_coef"])
    elif model_type == "DQN":
        model = DQN("MlpPolicy", env, verbose=1,
                    learning_rate=config["rl"]["learning_rate"],
                    gamma=config["rl"]["gamma"])
    else:
        raise ValueError(f"Unsupported model type: {model_type}")
    
    # Train
    print(f"Training {model_type} agent for {config['rl']['total_timesteps']} timesteps...")
    model.learn(total_timesteps=config["rl"]["total_timesteps"])
    
    # Save
    os.makedirs("models", exist_ok=True)
    model_path = f"models/{model_type}_agent"
    model.save(model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train()
