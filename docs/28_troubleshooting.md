# troubleshooting

If Java gateways exit, verify JAVA_HOME or unset it to use jdk4py. If Delta classes are missing, run bash scripts/jars.sh before starting a new JVM. For NumPy ABI errors reinstall requirements.lock. For an empty streaming aggregate, advance event time. If duplicate counts grow, inspect the original payload and updated values. For stale dashboards run checks.py and inspect /ready.
