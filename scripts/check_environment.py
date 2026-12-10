import importlib.util
import platform
import sys

print("Python:", sys.version)
print("Platform:", platform.platform())
for package in ("yaml", "requests"):
    print(f"{package} installed:", importlib.util.find_spec(package) is not None)
