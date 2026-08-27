#!/usr/bin/env python3
"""
SIH 2026 - Sentinel-2 CSV Watershed Prototype (Python version)
----------------------------------------------------------------
Input:
    watershed_satellite_data.csv

Run:
    python watershed_csv.py watershed_satellite_data.csv priority_output.csv

This Stage-1 version uses B03 and B08 only.
Updated with context managers and cleaner argument parsing.
"""

import argparse
import csv
import sys


def priority_from_ndwi(ndwi):
    """
    Preliminary moisture-based priority only:
        LOW    : relatively wet/water-like
        MEDIUM : intermediate
        HIGH   : relatively dry

    This is a prototype rule, not the final hydrological model.
    """
    if ndwi > 0.05:
        return "LOW"
    if ndwi >= -0.02:
        return "MEDIUM"
    return "HIGH"


def process_watershed_data(input_path, output_path):
    try:
        with open(input_path, "r", newline="", encoding="utf-8") as in_file, \
             open(output_path, "w", newline="", encoding="utf-8") as out_file:
            
            reader = csv.reader(in_file)
            writer = csv.writer(out_file)

            # Skip input header.
            try:
                header = next(reader)
            except StopIteration:
                print("Error: Input file is empty.", file=sys.stderr)
                return False

            # Write updated output header (ready for future DEM/slope addition if needed)
            writer.writerow([
                "row", "col", "easting_m", "northing_m", "longitude", "latitude",
                "green_B03", "nir_B08", "ndwi", "priority"
            ])

            total = 0
            low = 0
            medium = 0
            high = 0

            for line in reader:
                # Expecting at least 9 columns
                if len(line) < 9:
                    continue

                try:
                    row = int(line[0])
                    col = int(line[1])
                    easting = float(line[2])
                    northing = float(line[3])
                    longitude = float(line[4])
                    latitude = float(line[5])
                    green = float(line[6])
                    nir = float(line[7])
                except (ValueError, IndexError):
                    continue

                # Recalculate NDWI from B03/B08: (Green - NIR) / (Green + NIR)
                total_sum = green + nir
                ndwi = 0.0
                if abs(total_sum) > 1e-12:
                    ndwi = (green - nir) / total_sum

                priority = priority_from_ndwi(ndwi)

                if priority == "LOW":
                    low += 1
                elif priority == "MEDIUM":
                    medium += 1
                else:
                    high += 1

                writer.writerow([
                    row,
                    col,
                    f"{easting:.2f}",
                    f"{northing:.2f}",
                    f"{longitude:.7f}",
                    f"{latitude:.7f}",
                    f"{green:.0f}",
                    f"{nir:.0f}",
                    f"{ndwi:.6f}",
                    priority
                ])

                total += 1

        print("Finished successfully.")
        print(f"Pixels processed : {total}")
        print(f"LOW priority     : {low}")
        print(f"MEDIUM priority  : {medium}")
        print(f"HIGH priority    : {high}")
        print(f"Output written to: {output_path}")
        return True

    except OSError as e:
        print(f"File I/O error: {e}", file=sys.stderr)
        return False


def main():
    parser = argparse.ArgumentParser(description="Process Sentinel-2 watershed CSV data.")
    parser.add_argument("input_csv", help="Path to input watershed_satellite_data.csv")
    parser.add_argument("output_csv", help="Path to output priority_output.csv")
    
    args = parser.parse_args()

    success = process_watershed_data(args.input_csv, args.output_csv)
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()