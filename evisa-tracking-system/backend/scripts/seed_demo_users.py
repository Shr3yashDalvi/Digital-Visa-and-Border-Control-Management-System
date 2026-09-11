"""
Backwards-compatible alias for seed_test_users.

Prefer:
    python -m scripts.seed_test_users
"""

try:
    from scripts.seed_test_users import seed_test_users
except ImportError:
    from seed_test_users import seed_test_users


def seed_demo_users() -> None:
    seed_test_users()


if __name__ == "__main__":
    seed_demo_users()
