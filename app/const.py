NODE_SPECS = {
    "gpu-s": {"gpus": 1, "hourly_rate": 1.00},
    "gpu-m": {"gpus": 4, "hourly_rate": 4.50},
    "gpu-l": {"gpus": 8, "hourly_rate": 8.50},
}

VALID_GPU_REQUESTS = (1, 2, 4, 8)

PRIORITY_WEIGHTS = {
    "high": 0,
    "normal": 1,
    "low": 2,
}

MAX_ALIVE_NODES = 10
MIN_BILLING_SECONDS = 600  # 10-minute minimum per node
DEFAULT_IDLE_TIMEOUT_MINUTES = 5
