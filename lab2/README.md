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


-------------v2--------------
Timer unit: 1e-07 s

Total time: 72.8212 s
File: D:\Workaem\kursikdwa\Python\Pythonchik_labs\lab2\src\lab2\main.py
Function: main at line 6

Line #      Hits         Time  Per Hit   % Time  Line Contents
==============================================================
     6                                           @profile
     7                                           def main() -> None:
     8         1         24.0     24.0      0.0      if len(sys.argv) != 2:
     9                                                   print("Invalid parameters.", file=sys.stderr)
    10                                                   sys.exit(1)
    11                                           
    12         1         11.0     11.0      0.0      filepath = sys.argv[1]
    13         1          6.0      6.0      0.0      stats: dict[bytes, StationStats] = {}
    14                                           
    15         1          4.0      4.0      0.0      try:
    16         2       1739.0    869.5      0.0          with open(filepath, "rb") as f:
    17  10000001   60111690.0      6.0      8.3              for line in f:
    18  10000000   54272266.0      5.4      7.5                  idx = line.find(b";")
    19  10000000   46489969.0      4.6      6.4                  if idx == -1:
    20                                                               continue
    21                                           
    22  10000000   58438583.0      5.8      8.0                  station = line[:idx]
    23  10000000   88318734.0      8.8     12.1                  temp_val = float(line[idx + 1 :])
    24                                           
    25  10000000   68092860.0      6.8      9.4                  st = stats.get(station)
    26  10000000   46395786.0      4.6      6.4                  if st is None:
    27       411      12798.0     31.1      0.0                      st = StationStats()
    28       411      13592.0     33.1      0.0                      st.update(temp_val)
    29       411       2734.0      6.7      0.0                      stats[station] = st
    30                                                           else:
    31   9999589  306022386.0     30.6     42.0                      st.update(temp_val)
    32                                           
    33                                               except (FileNotFoundError, IOError, PermissionError) as e:
    34                                                   print(f"File opening error: {e}", file=sys.stderr)
    35                                                   sys.exit(1)
    36                                           
    37         1         13.0     13.0      0.0      output = []
    38       412       2778.0      6.7      0.0      for station in sorted(stats.keys()):
    39       411       1904.0      4.6      0.0          st = stats[station]
    40       411      28584.0     69.5      0.0          output.append(f"{station.decode('utf-8')};{st.min};{st.mean};{st.max}\n")
    41                                           
    42         1       5112.0   5112.0      0.0      sys.stdout.write("".join(output))

 72.82 seconds - D:\Workaem\kursikdwa\Python\Pythonchik_labs\lab2\src\lab2\main.py:6 - main


-------------v3--------------
Timer unit: 1e-07 s

Total time: 73.4998 s
File: D:\Workaem\kursikdwa\Python\Pythonchik_labs\lab2\src\lab2\main.py
Function: main at line 6

Line #      Hits         Time  Per Hit   % Time  Line Contents
==============================================================
     6                                           @profile
     7                                           def main() -> None:
     8         1         17.0     17.0      0.0      if len(sys.argv) != 2:
     9                                                   print("Invalid parameters.", file=sys.stderr)
    10                                                   sys.exit(1)
    11                                           
    12         1          8.0      8.0      0.0      filepath = sys.argv[1]
    13         1          6.0      6.0      0.0      stats: dict[bytes, StationStats] = {}
    14                                           
    15         1          4.0      4.0      0.0      try:
    16         2       2370.0   1185.0      0.0          with open(filepath, "rb") as f:
    17  10000001   60903470.0      6.1      8.3              for line in f:
    18  10000000   54543111.0      5.5      7.4                  idx = line.find(b";")
    19  10000000   46849282.0      4.7      6.4                  if idx == -1:
    20                                                               continue
    21                                           
    22  10000000   60130655.0      6.0      8.2                  station = line[:idx]
    23  10000000   91927218.0      9.2     12.5                  temp_val = float(line[idx + 1 :])
    24                                           
    25  10000000   69522768.0      7.0      9.5                  st = stats.get(station)
    26  10000000   46753476.0      4.7      6.4                  if st is None:
    27       411       9832.0     23.9      0.0                      st = StationStats()
    28       411       2150.0      5.2      0.0                      stats[station] = st
    29                                           
    30  10000000  304316628.0     30.4     41.4                  st.update(temp_val)
    31                                           
    32                                               except (FileNotFoundError, IOError, PermissionError) as e:
    33                                                   print(f"File opening error: {e}", file=sys.stderr)
    34                                                   sys.exit(1)
    35                                           
    36         1         14.0     14.0      0.0      output = []
    37       412       2634.0      6.4      0.0      for station in sorted(stats.keys()):
    38       411       1867.0      4.5      0.0          st = stats[station]
    39       411      28406.0     69.1      0.0          output.append(f"{station.decode('utf-8')};{st.min};{st.mean};{st.max}\n")
    40                                           
    41         1       4243.0   4243.0      0.0      sys.stdout.write("".join(output))

 73.50 seconds - D:\Workaem\kursikdwa\Python\Pythonchik_labs\lab2\src\lab2\main.py:6 - main


(Measure-Command { uv run lab2 data\measurements_10m.txt | Out-Null }).TotalSeconds
использовв эту команду время выходило такое: v1 10.5, v2 9, v3 8.95, но во 2 и 3 версиях вренмя по сути не менялось, просто оно то 9.1, то 8.9 в обоих случаях. За кадром была проверена v0 с чтением не в байт формате и без использования классов, 12.5.