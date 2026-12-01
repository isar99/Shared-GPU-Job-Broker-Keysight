JOBS_REQUIRED_GPUS = [1,2,4,8]
JOBS_PRIORITY = ["low", "normal", "high"]
NODE_TYPES = {
    "gpu-s": {
        "total_gpus": 1,
        "price_per_hr": 1.00
    },
    "gpu-m": {
        "total_gpus": 4,
        "price_per_hr": 4.50
    },
    "gpu-l": {
        "total_gpus": 8,
        "price_per_hr": 8.50
    },
}
