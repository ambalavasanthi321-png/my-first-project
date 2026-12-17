from pathlib import Path


data_file = Path("/data/run-count.txt")
data_file.parent.mkdir(parents=True, exist_ok=True)

if data_file.exists():
    run_count = int(data_file.read_text()) + 1
else:
    run_count = 1

data_file.write_text(str(run_count))
print("This volume has been used {} time(s).".format(run_count))
