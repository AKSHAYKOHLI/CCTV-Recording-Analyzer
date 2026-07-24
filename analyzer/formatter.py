class Formatter:

    @staticmethod
    def print_gap_report(gaps):

        print("\n" + "=" * 60)
        print("               RECORDING GAP ANALYSIS")
        print("=" * 60)

        if not gaps:
            print("\nNo recording gaps detected.")

        else:

            for index, gap in enumerate(gaps, start=1):

                duration = int(gap["gap_duration"].total_seconds())

                hours = duration // 3600
                minutes = (duration % 3600) // 60
                seconds = duration % 60

                print(f"\nGap #{index}")
                print("-" * 60)
                print(f"Camera        : {gap['camera']}")
                print(
                    f"Gap Start     : "
                    f"{gap['gap_start'].strftime('%d-%m-%Y %H:%M:%S')}"
                )
                print(
                    f"Gap End       : "
                    f"{gap['gap_end'].strftime('%d-%m-%Y %H:%M:%S')}"
                )
                print(
                    f"Gap Duration  : "
                    f"{hours:02}:{minutes:02}:{seconds:02}"
                )

        print("\n" + "=" * 60)

    @staticmethod
    def print_camera_statistics(camera_stats):

        print("\n" + "=" * 60)
        print("              CAMERA STATISTICS")
        print("=" * 60)

        for camera, stats in camera_stats.items():

            print(f"\nCamera : {camera}")
            print("-" * 60)
            print(f"Total Files        : {stats['total_files']}")
            print(f"Recording Duration : {stats['total_duration']} sec")
            print(f"Storage Used       : {stats['total_storage']} bytes")
            print(f"Recording Gaps     : {stats['gap_count']}")
            print(f"Missing Duration   : {int(stats['missing_duration'])} sec")


    @staticmethod
    def print_date_statistics(date_stats):

        print("\n" + "=" * 60)
        print("               DATE STATISTICS")
        print("=" * 60)

        for date, stats in date_stats.items():

            print(f"Date : {date.strftime('%d-%m-%Y')}")
            print("-" * 60)
            print(f"Cameras           : {stats['total_cameras']}")
            print(f"Total Files       : {stats['total_files']}")
            print(f"Recording Time    : {stats['total_duration']} sec")
            print(f"Storage Used      : {stats['total_storage']} bytes")
            print(f"Combined Gaps     : {stats['combined_gaps']}")
            print(f"Missing Duration  : {int(stats['missing_duration'])} sec")