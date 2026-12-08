from genai.orchestrator import metrics
data = metrics()
print("Gold results:" if data else "Run step 1 first.")
for name, rows in data.items():
    print(f"\n{name}")
    for row in rows:
        print(" ", row)
