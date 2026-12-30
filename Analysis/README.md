# Reproducing the motion analysis

The 11 plots in [Figures/Motion](../Figures/Motion) come from two CoppeliaSim EDU 4.10.0 runs. Both use the [supplied scene](../Project/FloorPalletizer.ttt) in a separate process. The add-on only changes the scene in memory. It does not save over the model. The ordinary Play button produces the cycle log alone.

## Data

| Export | Floor pallet | Raised pallet reconstruction |
|---|---|---|
| Joint angles and tool coordinates | [2,335 rows](Data/floor-motion.csv) | [3,313 rows](Data/raised-motion.csv) |
| Cycle events and tray centre errors | [18 cycles](Data/floor-cycles.csv) | [18 cycles](Data/raised-cycles.csv) |
| Post-run idle checkpoints | [12 samples](Data/floor-idle.csv) | [12 samples](Data/raised-idle.csv) |

- Motion files start at the initial pose. The sensing callback reads all six joint positions and the world position of the PadTip after each 50 ms step. Each timestamp marks the end of that step. The last row records the final return. The controller assigns joint positions directly, so these are kinematic readings.
- Cycle files contain one row per return. Coordinates are in metres, event times in seconds and tray centre error in millimetres. The release point in the motion log is the contact point on the top of the tray. The centre is 70 mm lower. The floor cycle records match [the reference CSV](../Project/Reference-Run.csv) in every field.
- Idle files record the simulation clock every 5 s during one 60 s wait after the last return. The zero-delay value comes from the last cycle record. These checkpoints model time lost to a possible pallet change. No physical swap or second pallet is simulated.
- The motion plot for one transfer starts at the first ready signal (1.50 s) and ends at the first return (7.90 s). Angular velocity is the difference between successive angle readings divided by the interval, plotted at its midpoint. There are no angle wraps on these paths. Peaks use the absolute value over the entire floor run.
- The simulated arm follows the same horizontal targets on each layer. The top view uses layer 1 to avoid drawing the same lines twice. The 3D view includes both layers from contact through release. Axes are scaled independently for clarity. The reach circle provides a plan-view reference. It does not represent the full reachable volume with joint and orientation constraints.

## Rebuild the charts from the included logs

From the repository root with Python 3.10 or later, run the following in a virtual environment.

```sh
python -m pip install -r Analysis/requirements.txt
python Analysis/plot.py
```

The script checks sample spacing, the 18 release poses, cycle totals, idle checkpoints, wrist compensation and the reference data before exporting the PNG files. The joint speed comparison uses [ABB data sheet ROB0109 EN, page 2](https://library.e.abb.com/public/497536a777264797bc983539cad14456/ROB0109EN_G_en_S_IRB%204600%2C%20data%20sheet%2C%20PDF.pdf?x-sign=%2BomWb5E6NNbTJCSGromyCdrEGqtK5uWANc%2F5fIhmVH21sRaalzUVBbZ1GNS6hbFf#page=2). It cannot establish acceleration, motor torque, grip or continuous speed compliance under load.

## Capture another run

On Windows, run the following from the repository root in PowerShell. Adjust the executable path for the installation. Each invocation creates a new temporary folder for each mode. Retain the CSVs separately or copy them into a working copy of Data using the filenames in the table above. Rename floor_cycles.csv to the corresponding mode's cycles file for either run.

```powershell
$exe = 'C:\Program Files\CoppeliaRobotics\CoppeliaSimEdu\coppeliaSim.exe'
$addon = (Resolve-Path 'Analysis/Capture.lua').Path
foreach ($mode in 'floor','raised') {
    $work = Join-Path $env:TEMP ("IRB4600-" + $mode + "-" + [guid]::NewGuid())
    New-Item -ItemType Directory -Path $work | Out-Null
    Copy-Item -LiteralPath 'Project/FloorPalletizer.ttt' -Destination $work
    $arguments = @('-h', ('-a"{0}"' -f $addon), ('-g"{0}"' -f $work), "-g$mode")
    Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory (Split-Path $exe) -Wait -WindowStyle Hidden
    Write-Output $work
    Get-Content (Join-Path $work 'capture.txt')
}
```

Expected final return times are 116.70 s and 165.60 s. The clock runs for another 60 s solely for the idle test. A timeout or missing final return indicates an incomplete run.

## What the raised configuration represents

The original raised scene was unavailable. We reconstructed its schedule from [the project report](../Project/Report.pdf) using the same floor scene. The add-on lifts the 22 pallet components by 365 mm, sets the starting tool height to 1190 mm, reduces belt speed to 0.50 m/s, and restores the sequential movements. We split the 1.40 s approach and lift equally and the 0.30 s grip and release equally. For each 3.70 s crossing we assumed 2.50 s horizontal travel and 1.20 s vertical travel. This restores the documented total and sequence. The intermediate joint traces depend on those assumptions. The replay does not model the stand as an obstacle.

The same floor and reconstructed cycle times were obtained on repeat runs. The full motion CSVs are from the final captures. Time differences reflect the whole schedule and geometry together. They do not measure the isolated effect of deck height.
