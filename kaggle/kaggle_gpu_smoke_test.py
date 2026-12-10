"""Run this cell/script inside a Kaggle notebook with GPU accelerator enabled."""
import torch

print("PyTorch:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())
print("GPU count:", torch.cuda.device_count())

if not torch.cuda.is_available():
    raise SystemExit("CUDA GPU not detected. Check Kaggle Notebook > Settings > Accelerator.")

for index in range(torch.cuda.device_count()):
    props = torch.cuda.get_device_properties(index)
    print(f"GPU {index}: {props.name}")
    print(f"VRAM {index}: {props.total_memory / 1024**3:.2f} GB")

print("GPU smoke test passed.")
