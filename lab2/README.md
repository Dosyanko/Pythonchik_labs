--------------v1-------------
Timer unit: 1e-07 s

Total time: 71.5746 s
File: D:\Workaem\kursikdwa\Python\Pythonchik_labs\lab2\src\lab2\main.py
Function: main at line 7

Line #      Hits         Time  Per Hit   % Time  Line Contents
==============================================================
     7                                           @profile
     8                                           def main() -> None:
     9         1         30.0     30.0      0.0      if len(sys.argv) != 2:
    10                                                   print("Invalid parameters.", file=sys.stderr)
    11                                                   sys.exit(1)
    12                                           
    13         1         12.0     12.0      0.0      filepath = sys.argv[1]
    14         1          7.0      7.0      0.0      stats: dict[bytes, StationStats] = {}
    15                                           
    16         1          5.0      5.0      0.0      try:
    17         2       2000.0   1000.0      0.0          with open(filepath, "rb") as f:
    18  10000001   58880097.0      5.9      8.2              for line in f:
    19  10000000   52080923.0      5.2      7.3                  idx = line.find(b";")
    20  10000000   45282088.0      4.5      6.3                  if idx == -1:
    21                                                               continue
    22                                           
    23  10000000   56337875.0      5.6      7.9                  station = line[:idx]
    24  10000000   95316767.0      9.5     13.3                  temp_int = int(float(line[idx + 1 :]) * 10)
    25                                           
    26  10000000   63778840.0      6.4      8.9                  st = stats.get(station)
    27  10000000   44521035.0      4.5      6.2                  if st is None:
    28       411       9925.0     24.1      0.0                      st = StationStats()
    29       411      10801.0     26.3      0.0                      st.update(temp_int)
    30       411       2222.0      5.4      0.0                      stats[station] = st
    31                                                           else:
    32   9999589  299485480.0     29.9     41.8                      st.update(temp_int)
    33                                           
    34                                               except (FileNotFoundError, IOError, PermissionError) as e:
    35                                                   print(f"File opening error: {e}", file=sys.stderr)
    36                                                   sys.exit(1)
    37                                           
    38         1         11.0     11.0      0.0      output = []
    39       412       2713.0      6.6      0.0      for station in sorted(stats.keys()):
    40       411       1880.0      4.6      0.0          st = stats[station]
    41       411      27874.0     67.8      0.0          output.append(f"{station.decode('utf-8')};{st.format_tenths()}\n")
    42                                           
    43         1       5896.0   5896.0      0.0      sys.stdout.write("".join(output))

 71.57 seconds - D:\Workaem\kursikdwa\Python\Pythonchik_labs\lab2\src\lab2\main.py:7 - main
