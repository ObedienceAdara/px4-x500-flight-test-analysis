from px4_flight_test.cli import main

if __name__ == "__main__":
    import sys
    sys.argv = ["px4-flight-test", "validate", *sys.argv[1:]]
    main()
