import gymnasium as gym
import numpy as np

class TradingEnv(gym.Env):

    def __init__(self, df):
        super().__init__()
        self.df = df
        self.current = 0
        self.position = 0

        self.action_space = gym.spaces.Discrete(4)
        self.observation_space = gym.spaces.Box(
            low=-np.inf, high=np.inf, shape=(5,), dtype=np.float32
        )

    def reset(self, seed=None, options=None):
        self.current = 0
        self.position = 0
        return self._get_obs(), {}

    def step(self, action):
        price = self.df.iloc[self.current]["close"]
        reward = 0

        if action == 1:
            self.position = 1
        elif action == 2:
            self.position = -1
        elif action == 3:
            self.position = 0

        self.current += 1
        done = self.current >= len(self.df)-1

        next_price = self.df.iloc[self.current]["close"]
        reward = (next_price - price) * self.position

        return self._get_obs(), reward, done, False, {}

    def _get_obs(self):
        row = self.df.iloc[self.current]
        return np.array([
            row["close"],
            row["rsi"],
            row["atr"],
            row["vwap"],
            self.position
        ], dtype=np.float32)
