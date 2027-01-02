"""Check two original public archives against the recorded hashes, offline."""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET


def inspect(path, record):
    with path.open("rb") as stream:
        blob = stream.read(1_200_001)
    if len(blob) != record["bytes"] or hashlib.sha256(blob).hexdigest() != record["zip_sha256"]:
        raise ValueError(f"{path.name}: not the recorded ZIP for run {record['run']}")
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        if archive.namelist() != ["jest-junit.xml"]:
            raise ValueError("Unexpected contents")
        with archive.open("jest-junit.xml") as stream:
            xml = stream.read(1_000_001)
    if len(xml) > 1_000_000 or hashlib.sha256(xml).hexdigest() != record["xml_sha256"]:
        raise ValueError("Unexpected JUnit XML digest")
    tree = ET.fromstring(xml)
    if any(node.tag in {"failure", "error", "skipped"} for node in tree.iter()):
        raise ValueError("Unexpected non-passing test")
    cases = Counter((suite.get("name"), t.get("classname"), t.get("name"))
                    for suite in tree.iter("testsuite") for t in suite.findall("testcase"))
    if sum(cases.values()) != record["tests"] or not cases:
        raise ValueError("Unexpected number of tests")
    print(f"{record['run']}: ZIP and XML match; {sum(cases.values())} tests")
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("earlier", type=Path)
    parser.add_argument("planned", type=Path)
    args = parser.parse_args()
    receipt = json.loads(Path(__file__).with_name("receipt.json").read_bytes())
    baseline = inspect(args.earlier, receipt["baseline"])
    planned = inspect(args.planned, receipt["expected"])
    if baseline != planned or receipt["baseline"]["zip_sha256"] == receipt["expected"]["zip_sha256"]:
        raise ValueError("Expected the same test identities but different archives")
    print("Same test identities, different ZIPs. This checks the record, not the private engine.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, zipfile.BadZipFile, ET.ParseError) as error:
        raise SystemExit(str(error))
