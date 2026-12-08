import time

print("Starting CPU test...")

end_time = time.time() + 20

while time.time() < end_time:
    sum(i * i for i in range(10000))

print("CPU test completed!")