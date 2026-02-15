import argparse
import os
import sys
from core import MaskerCore

def process_path(masker, input_path, output_path, mode):
    if os.path.isfile(input_path):
        # If output_path is a directory, append the filename
        if os.path.isdir(output_path) or output_path.endswith('/') or output_path.endswith('\\'):
            final_output = os.path.join(output_path, os.path.basename(input_path))
        else:
            final_output = output_path
        
        print(f"Processing file: {input_path} -> {final_output}")
        masker.process_file(input_path, final_output, mode)
    
    elif os.path.isdir(input_path):
        print(f"Processing directory: {input_path}")
        for root, dirs, files in os.walk(input_path):
            for file in files:
                # Relative path to maintain structure
                rel_path = os.path.relpath(os.path.join(root, file), input_path)
                target_path = os.path.join(output_path, rel_path)
                
                source_path = os.path.join(root, file)
                print(f"  {source_path} -> {target_path}")
                masker.process_file(source_path, target_path, mode)
    else:
        print(f"Error: Path {input_path} not found.")

def main():
    parser = argparse.ArgumentParser(description="SQL-Masker: Anonymize and restore SQL code.")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Mask command
    mask_parser = subparsers.add_parser("mask", help="Mask sensitive information")
    mask_parser.add_argument("input", help="Input file or directory")
    mask_parser.add_argument("output", help="Output directory or file")
    mask_parser.add_argument("--mapping", "-p", default="mapping.json", help="Path to mapping.json")

    # Unmask command
    unmask_parser = subparsers.add_parser("unmask", help="Restore masked information")
    unmask_parser.add_argument("input", help="Input file or directory")
    unmask_parser.add_argument("output", help="Output directory or file")
    unmask_parser.add_argument("--mapping", "-p", default="mapping.json", help="Path to mapping.json")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    if not os.path.exists(args.mapping):
        print(f"Error: Mapping file '{args.mapping}' not found.")
        sys.exit(1)

    masker = MaskerCore(args.mapping)
    process_path(masker, args.input, args.output, args.command)
    print(f"\nFinished {args.command} processing.")

if __name__ == "__main__":
    main()
