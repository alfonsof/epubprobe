# epubprobe.py
# This utility allows to get metadata information from a EPUB file

import sys
import os
import argparse
from epub_metadata_parser import (
    get_epub_metadata,
    extract_epub_values,
    DublinCoreField
)


def get_epub_info(epub_file):
    """
    Extracts and displays metadata information
    from an epub file using a metadata parser.
    """

    print(f"\n{'='*50}")
    print(f"ANALYZING FILE: {os.path.basename(epub_file)}")
    print(f"{'='*50}\n")

    meta = get_epub_metadata(epub_file)
    
    print("=== EPUB METADATA ===")
    print(f"  OPF path    : {meta['opf_path']}")
    print(f"  EPUB version: {meta['epub_version']}")

    print("\n=== DUBLIN CORE METADATA ===")
    for field_name, values in meta['dublin_core'].items():
        for v in values:
            value, file_as = extract_epub_values(v)
            field = DublinCoreField(field_name, value, file_as)
            print(f"  {field.label.ljust(15)}: {field.format_value()}")
            if field.file_as is not None:
                print(f"  {field.format_file_as():<15}: {field.file_as}")

    print("\n=== OPF PACKAGE META ===")
    for k, v in meta['opf_meta'].items():
        print(f"  {k.ljust(30)}: {v}")

    print("\n=== META EXTENDED (refines) ===")
    for ref_id, props in meta['meta_extended'].items():
        print(f"  #{ref_id}:")
        for p in props:
            print(f"    {p['property'].ljust(15)}: {p['value']}")

    print("\n=== ACCESIBILITY ===")
    if meta['accessibility']:
        for k, v in meta['accessibility'].items():
            print(f"  {k.ljust(30)}: {v}")
    else:
        print("  (Not accesibility metadata)")
    print(f"\n{'='*50}\n")
    return


if __name__ == "__main__":
    # Command-line argument parser setup
    parser = argparse.ArgumentParser(
        description="Extracts and displays metadata information from an epub file."
    )
    parser.add_argument(
        "epub_file", 
        type=str, 
        help="The full path to the epub file to analyze."
    )
    
    args = parser.parse_args()

    epub_file = args.epub_file

    if not os.path.exists(epub_file):
        print(f"❌ Error: The file '{epub_file}' was not found.")
        sys.exit(1)

    get_epub_info(epub_file)
