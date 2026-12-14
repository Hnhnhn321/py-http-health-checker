"""CLI for concurrent HTTP endpoint health checking."""

import argparse
from src.checker import check_many


def main() -> None:
    parser = argparse.ArgumentParser(description="Check HTTP endpoint health")
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--timeout", type=float, default=3.0)
    args = parser.parse_args()

    for res in check_many(args.urls, timeout=args.timeout):
        state = "UP" if res.ok else "DOWN"
        print(f"[{state}] {res.url} status={res.status_code} latency={res.latency_ms}ms")


if __name__ == "__main__":
    main()
