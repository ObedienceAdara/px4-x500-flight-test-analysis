from px4_flight_test.cli import main

if __name__ == "__main__":
    import sys
    sys.argv = ["px4-flight-test", "analyze", *sys.argv[1:]]
    main()
