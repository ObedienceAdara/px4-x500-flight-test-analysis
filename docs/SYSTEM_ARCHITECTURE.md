# System architecture

```text
Test definitions + mission + parameter profile
                    |
                    v
          PX4 SITL / Gazebo X500
                    |
                    v
             PX4 ULog record
                    |
                    v
           ULog inspection/validation
                    |
                    v
    Topic extraction + time synchronisation
                    |
                    v
      Coordinate / validity preprocessing
                    |
                    v
     Position / altitude / attitude / rate metrics
                    |
                    v
        Per-run CSV + JSON + plots
                    |
                    v
          Run comparison + report
```

PX4 supplies the autopilot implementation. Gazebo supplies the simulated vehicle and environment. This project observes their behaviour; it does not implement the PX4 flight controller.

The ULog reader identifies recorded datasets, instances and fields. PX4 topics publish at different update rates, so signals are aligned to a selected reference timeline. Interpolation must not extrapolate beyond source coverage or bridge long invalid gaps.

PX4 local position is NED: x north, y east and z down. Altitude relative to the local origin is therefore -z. Body angular rates use the FRD body frame and rad/s.

Metrics are calculated only from samples whose required fields are finite and valid. Every result must preserve data-coverage information and the test/run manifest.
