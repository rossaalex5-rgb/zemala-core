import random

NUM_AGENTS = 50

# Positionen der Agenten zufällig erzeugen
positions = [(random.randint(0, 100), random.randint(0, 100)) for _ in range(NUM_AGENTS)]

# mittlerer Punkt der Agenten
avg_x = sum(x for x, y in positions) / NUM_AGENTS
avg_y = sum(y for x, y in positions) / NUM_AGENTS

# Ausgabe der Positionen
print("Positionen der Agenten:")
for p in positions:
    print(p)

print(f"\nMittlerer Punkt der Agenten: ({avg_x:.2f}, {avg_y:.2f})")

# Ausgabe in Datei
with open("emergenter_impuls.txt", "w") as f:
    f.write("Positionen der Agenten:\n")
    for p in positions:
        f.write(f"{p}\n")
    f.write(f"\nMittlerer Punkt der Agenten: ({avg_x:.2f}, {avg_y:.2f})\n")
