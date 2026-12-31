"""Compare resting and stimulated voltage in synthetic microvolt recordings."""

from .voltage import response_uv

if __name__ == "__main__":
    change = response_uv(baseline=[2, 4, 6], stimulus=[7, 8, 500])
    print(f"Baseline-corrected response: {change:g} microvolts")
